"""
Cycle Detector — The heart of Siener AI.

Detects dominant market cycles using:
- FFT (Fast Fourier Transform) for dominant frequency identification
- Wavelet analysis for time-varying cycle detection
- ECM-like analysis (3,141-day primary cycle + harmonics)
- Turning point identification

Based on Martin Armstrong's Economic Confidence Model principles:
markets move in cycles, not lines. Everything is cyclical.
"""

import logging
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Optional

import numpy as np
import pandas as pd
from scipy import signal
from scipy.fft import fft, fftfreq

logger = logging.getLogger(__name__)

# Armstrong's ECM primary cycle in days
ECM_PRIMARY_CYCLE = 3141  # ~8.6 years
ECM_HARMONICS = [3141, 1047, 349, 116, 39]  # primary, 1/3, 1/9, 1/27, 1/81


@dataclass
class CycleResult:
    """A detected market cycle."""
    period_days: float
    strength: float           # 0.0-1.0 normalized power
    phase_position: float     # 0.0-1.0 where in the cycle we are
    phase_label: str          # "expansion", "contraction", "turning_point"
    confidence: float         # 0.0-1.0 confidence in this detection
    next_turning_point: Optional[datetime] = None


@dataclass
class CycleAnalysis:
    """Complete cycle analysis for a symbol."""
    symbol: str
    analysis_date: datetime
    primary_cycle: Optional[CycleResult]
    harmonic_cycles: list[CycleResult]
    turning_points: list[dict]
    overall_confidence: float


class CycleDetector:
    """
    Detects dominant market cycles in price data.

    Uses multiple methods:
    1. FFT spectral analysis for stationary cycles
    2. Wavelet analysis for time-varying cycles
    3. Autocorrelation for cycle validation
    4. ECM model alignment for known cycles
    """

    def __init__(self, min_period: int = 5, max_period: int = 5000):
        """
        Args:
            min_period: Minimum cycle period in trading days to consider
            max_period: Maximum cycle period in trading days to consider
        """
        self.min_period = min_period
        self.max_period = max_period

    def analyze(self, df: pd.DataFrame, symbol: str = "UNKNOWN") -> CycleAnalysis:
        """
        Full cycle analysis on price data.

        Args:
            df: DataFrame with columns ['close'] and datetime index
            symbol: Ticker symbol for reporting

        Returns:
            CycleAnalysis with all detected cycles and turning points
        """
        if df.empty or 'close' not in df.columns:
            return self._empty_analysis(symbol)

        prices = df['close'].values
        dates = df.index

        # Remove NaN
        mask = ~np.isnan(prices)
        prices = prices[mask]
        dates = dates[mask]

        if len(prices) < self.min_period * 2:
            return self._empty_analysis(symbol)

        # Detrend the price series
        detrended = self._detrend(prices)

        # Method 1: FFT spectral analysis
        fft_cycles = self._fft_detect(detrended)

        # Method 2: Autocorrelation validation
        acf_cycles = self._autocorrelation_detect(detrended)

        # Method 3: ECM model alignment
        ecm_cycles = self._ecm_align(fft_cycles, acf_cycles)

        # Method 4: Wavelet analysis for time-varying cycles
        wavelet_results = self._wavelet_detect(prices, dates)

        # Combine and score
        primary = self._identify_primary(ecm_cycles, wavelet_results)
        harmonics = self._identify_harmonics(ecm_cycles, primary)
        turning_points = self._find_turning_points(dates, wavelet_results, primary)

        overall_confidence = self._compute_overall_confidence(primary, harmonics)

        return CycleAnalysis(
            symbol=symbol,
            analysis_date=datetime.now(),
            primary_cycle=primary,
            harmonic_cycles=harmonics,
            turning_points=turning_points,
            overall_confidence=overall_confidence,
        )

    def _detrend(self, prices: np.ndarray) -> np.ndarray:
        """Remove linear trend from price series for cycle detection."""
        x = np.arange(len(prices))
        slope, intercept = np.polyfit(x, prices, 1)
        trend = slope * x + intercept
        return prices - trend

    def _fft_detect(self, detrended: np.ndarray) -> list[tuple[float, float]]:
        """
        Detect cycles using FFT spectral analysis.

        Returns:
            List of (period_days, strength) tuples sorted by strength
        """
        n = len(detrended)
        # Zero-pad to next power of 2 for better frequency resolution
        n_padded = 2 ** int(np.ceil(np.log2(n)))
        padded = np.pad(detrended, (0, n_padded - n), mode='constant')

        yf = fft(padded)
        freqs = fftfreq(n_padded)

        # Only positive frequencies, within our period range
        positive_mask = freqs > 0
        freqs = freqs[positive_mask]
        power = np.abs(yf[positive_mask])

        # Convert frequency to period in days
        periods = 1.0 / freqs
        valid = (periods >= self.min_period) & (periods <= self.max_period)

        valid_periods = periods[valid]
        valid_power = power[valid]

        if len(valid_periods) == 0:
            return []

        # Find peaks in the power spectrum
        peaks, properties = signal.find_peaks(
            valid_power,
            height=np.percentile(valid_power, 80),
            distance=max(1, len(valid_power) // 20),
        )

        # Normalize power to 0-1
        max_power = valid_power.max() if len(valid_power) > 0 else 1.0
        max_power = max(max_power, 1e-10)

        results = []
        for peak in peaks:
            period = float(valid_periods[peak])
            strength = float(valid_power[peak] / max_power)
            results.append((period, min(strength, 1.0)))

        # Sort by strength descending
        results.sort(key=lambda x: x[1], reverse=True)
        return results

    def _autocorrelation_detect(self, detrended: np.ndarray) -> list[tuple[float, float]]:
        """
        Validate cycles using autocorrelation.

        Returns:
            List of (period_days, strength) tuples
        """
        n = len(detrended)
        max_lag = min(self.max_period, n // 2)
        min_lag = max(self.min_period, 1)

        if max_lag <= min_lag:
            return []

        # Compute autocorrelation for all relevant lags
        lags = np.arange(min_lag, max_lag)
        acf_values = []

        for lag in lags:
            if lag >= n:
                continue
            corr = np.corrcoef(detrended[:-lag], detrended[lag:])[0, 1]
            if not np.isnan(corr):
                acf_values.append((float(lag), abs(float(corr))))

        if not acf_values:
            return []

        # Find peaks in ACF (high positive correlation = cycle)
        acf_array = np.array([v[1] for v in acf_values])
        peaks, _ = signal.find_peaks(
            acf_array,
            height=np.percentile(acf_array, 75),
            distance=max(1, len(acf_array) // 10),
        )

        results = []
        for peak in peaks:
            results.append(acf_values[peak])

        results.sort(key=lambda x: x[1], reverse=True)
        return results

    def _ecm_align(
        self,
        fft_cycles: list[tuple[float, float]],
        acf_cycles: list[tuple[float, float]],
    ) -> list[tuple[float, float, float]]:
        """
        Align detected cycles with ECM model frequencies.

        Checks if detected cycles match known ECM harmonics and boosts
        confidence for cycles that align.

        Returns:
            List of (period_days, strength, ecm_alignment_score) tuples
        """
        combined = {}

        # Add FFT results
        for period, strength in fft_cycles:
            combined[period] = max(combined.get(period, 0), strength * 0.7)

        # Add ACF results (weighted lower)
        for period, strength in acf_cycles:
            combined[period] = max(combined.get(period, 0), strength * 0.3)

        # Check alignment with ECM harmonics
        results = []
        for period, strength in combined.items():
            alignment = self._ecm_alignment_score(period)
            # Boost strength for ECM-aligned periods
            boosted_strength = min(strength * (1.0 + alignment * 0.3), 1.0)
            results.append((period, boosted_strength, alignment))

        results.sort(key=lambda x: x[1], reverse=True)
        return results

    def _ecm_alignment_score(self, period: float) -> float:
        """
        Score how well a detected period aligns with ECM harmonics.

        Returns 0.0-1.0 where 1.0 = perfect alignment.
        """
        best_score = 0.0
        for harmonic in ECM_HARMONICS:
            # Check if period is close to a harmonic
            ratio = period / harmonic
            if 0.7 <= ratio <= 1.3:
                # Score based on proximity
                distance = abs(1.0 - ratio)
                score = max(0.0, 1.0 - distance / 0.3)
                best_score = max(best_score, score)
        return best_score

    def _wavelet_detect(
        self, prices: np.ndarray, dates: pd.DatetimeIndex
    ) -> dict:
        """
        Time-varying cycle detection using continuous wavelet transform.

        Returns dict with 'phase_positions', 'frequencies', 'power'.
        """
        n = len(prices)
        if n < 10:
            return {}

        # Use Ricker (Mexican hat) wavelet for cycle detection
        widths = np.arange(1, min(128, n // 2))

        try:
            cwt_matrix = signal.cwt(prices, signal.ricker, widths)
        except Exception:
            return {}

        # Find dominant frequency at each time point
        power = np.abs(cwt_matrix)
        dominant_idx = np.argmax(power, axis=0)
        dominant_widths = widths[dominant_idx]

        # Convert wavelet widths to approximate periods
        # (Ricker wavelet period ≈ width * sqrt(2) * pi)
        periods = dominant_widths * np.sqrt(2) * np.pi

        # Compute phase positions (0-1 within each cycle)
        phase_positions = self._compute_phase_positions(dominant_widths, n)

        return {
            "phase_positions": phase_positions,
            "periods": periods,
            "power": power.max(axis=0).tolist(),
            "dates": dates,
        }

    def _compute_phase_positions(
        self, widths: np.ndarray, n: int
    ) -> np.ndarray:
        """Compute phase position (0-1) based on wavelet widths."""
        # Simple approach: track cumulative phase
        phases = np.zeros(n)
        cumulative = 0.0

        for i in range(1, n):
            if widths[i] > 0:
                step = 1.0 / max(widths[i], 1.0)
                cumulative += step
                phases[i] = cumulative % 1.0
            else:
                phases[i] = phases[i - 1]

        return phases

    def _identify_primary(
        self,
        ecm_cycles: list[tuple[float, float, float]],
        wavelet_results: dict,
    ) -> Optional[CycleResult]:
        """Identify the primary dominant cycle."""
        if not ecm_cycles:
            return None

        period, strength, alignment = ecm_cycles[0]
        confidence = strength * 0.7 + alignment * 0.3

        # Determine phase from wavelet if available
        phase_pos = 0.35  # default mid-expansion
        if wavelet_results and len(wavelet_results.get("phase_positions", [])) > 0:
            phase_pos = float(wavelet_results["phase_positions"][-1])

        phase_label = self._phase_to_label(phase_pos)

        # Estimate next turning point
        next_turn = None
        if phase_pos < 0.5:
            days_to_peak = (0.5 - phase_pos) * period
        else:
            days_to_peak = (1.0 - phase_pos + 0.5) * period
        next_turn = datetime.now() + timedelta(days=int(days_to_peak))

        return CycleResult(
            period_days=period,
            strength=strength,
            phase_position=phase_pos,
            phase_label=phase_label,
            confidence=confidence,
            next_turning_point=next_turn,
        )

    def _identify_harmonics(
        self,
        ecm_cycles: list[tuple[float, float, float]],
        primary: Optional[CycleResult],
    ) -> list[CycleResult]:
        """Identify harmonic cycles related to the primary."""
        harmonics = []

        if primary is None:
            return harmonics

        primary_period = primary.period_days

        for period, strength, alignment in ecm_cycles[1:6]:  # top 5 after primary
            # Check if this is a harmonic of the primary
            ratio = max(period, primary_period) / min(period, primary_period)
            is_harmonic = (
                abs(ratio - round(ratio)) < 0.15 or  # near-integer ratio
                alignment > 0.5  # ECM-aligned
            )

            if is_harmonic:
                harmonics.append(CycleResult(
                    period_days=period,
                    strength=strength * 0.8,
                    phase_position=0.35,  # approximate
                    phase_label="expansion",
                    confidence=strength * 0.6 + alignment * 0.2,
                ))

        return harmonics

    def _find_turning_points(
        self,
        dates: pd.DatetimeIndex,
        wavelet_results: dict,
        primary: Optional[CycleResult],
    ) -> list[dict]:
        """Identify cycle turning points (peaks and troughs)."""
        turning_points = []

        if primary is None:
            return turning_points

        # Use wavelet phase to find where phase crosses 0.0, 0.25, 0.5, 0.75
        if not wavelet_results:
            # Fallback: estimate from primary cycle
            period = primary.period_days
            now = datetime.now()

            for i in range(4):
                days_offset = int(period * (i * 0.25 - primary.phase_position))
                turn_date = now + timedelta(days=days_offset)
                turn_type = ["trough", "mid_cycle", "peak", "mid_cycle"][i]

                if days_offset > 0:  # future only
                    turning_points.append({
                        "date": turn_date.strftime("%Y-%m-%d"),
                        "type": turn_type,
                        "confidence": primary.confidence * 0.8,
                        "cycle_position": i * 0.25,
                    })

        return turning_points

    def _phase_to_label(self, phase: float) -> str:
        """Convert phase position (0-1) to a human label."""
        if phase < 0.15:
            return "trough"
        elif phase < 0.40:
            return "early_expansion"
        elif phase < 0.55:
            return "peak"
        elif phase < 0.85:
            return "contraction"
        else:
            return "late_contraction"

    def _compute_overall_confidence(
        self,
        primary: Optional[CycleResult],
        harmonics: list[CycleResult],
    ) -> float:
        """Compute overall confidence score for the analysis."""
        if primary is None:
            return 0.0

        base = primary.confidence * 0.6
        harmonic_boost = 0.0

        if harmonics:
            harmonic_strength = np.mean([h.strength for h in harmonics])
            harmonic_boost = min(harmonic_strength * 0.4, 0.4)

        return min(base + harmonic_boost, 1.0)

    def _empty_analysis(self, symbol: str) -> CycleAnalysis:
        """Return empty analysis for insufficient data."""
        return CycleAnalysis(
            symbol=symbol,
            analysis_date=datetime.now(),
            primary_cycle=None,
            harmonic_cycles=[],
            turning_points=[],
            overall_confidence=0.0,
        )
