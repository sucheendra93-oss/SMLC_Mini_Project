export const FEATURE_GROUPS = [
  {
    title: 'Fetal Heart Rate & Variability',
    fields: [
      { name: 'baseline value', label: 'Baseline FHR', unit: 'bpm' },
      { name: 'abnormal_short_term_variability', label: 'Abnormal Short-Term Variability', unit: '%' },
      { name: 'mean_value_of_short_term_variability', label: 'Mean Short-Term Variability', unit: 'ms' },
      { name: 'percentage_of_time_with_abnormal_long_term_variability', label: 'Abnormal Long-Term Variability', unit: '%' },
      { name: 'mean_value_of_long_term_variability', label: 'Mean Long-Term Variability', unit: 'ms' },
    ],
  },
  {
    title: 'Movements & Contractions',
    fields: [
      { name: 'accelerations', label: 'Accelerations', unit: 'per sec' },
      { name: 'fetal_movement', label: 'Fetal Movement', unit: 'per sec' },
      { name: 'uterine_contractions', label: 'Uterine Contractions', unit: 'per sec' },
    ],
  },
  {
    title: 'Decelerations',
    fields: [
      { name: 'light_decelerations', label: 'Light Decelerations', unit: 'per sec' },
      { name: 'severe_decelerations', label: 'Severe Decelerations', unit: 'per sec' },
      { name: 'prolongued_decelerations', label: 'Prolonged Decelerations', unit: 'per sec' },
    ],
  },
  {
    title: 'FHR Histogram',
    fields: [
      { name: 'histogram_width', label: 'Histogram Width' },
      { name: 'histogram_min', label: 'Histogram Min' },
      { name: 'histogram_max', label: 'Histogram Max' },
      { name: 'histogram_number_of_peaks', label: 'Number of Peaks' },
      { name: 'histogram_number_of_zeroes', label: 'Number of Zeroes' },
      { name: 'histogram_mode', label: 'Mode' },
      { name: 'histogram_mean', label: 'Mean' },
      { name: 'histogram_median', label: 'Median' },
      { name: 'histogram_variance', label: 'Variance' },
      { name: 'histogram_tendency', label: 'Tendency' },
    ],
  },
]

export const SAMPLE_CASES = {
  Normal: {
    'baseline value': 132.0, accelerations: 0.006, fetal_movement: 0.0, uterine_contractions: 0.006,
    light_decelerations: 0.003, severe_decelerations: 0.0, prolongued_decelerations: 0.0,
    abnormal_short_term_variability: 17.0, mean_value_of_short_term_variability: 2.1,
    percentage_of_time_with_abnormal_long_term_variability: 0.0, mean_value_of_long_term_variability: 10.4,
    histogram_width: 130.0, histogram_min: 68.0, histogram_max: 198.0, histogram_number_of_peaks: 6.0,
    histogram_number_of_zeroes: 1.0, histogram_mode: 141.0, histogram_mean: 136.0, histogram_median: 140.0,
    histogram_variance: 12.0, histogram_tendency: 0.0,
  },
  Suspect: {
    'baseline value': 120.0, accelerations: 0.0, fetal_movement: 0.0, uterine_contractions: 0.0,
    light_decelerations: 0.0, severe_decelerations: 0.0, prolongued_decelerations: 0.0,
    abnormal_short_term_variability: 73.0, mean_value_of_short_term_variability: 0.5,
    percentage_of_time_with_abnormal_long_term_variability: 43.0, mean_value_of_long_term_variability: 2.4,
    histogram_width: 64.0, histogram_min: 62.0, histogram_max: 126.0, histogram_number_of_peaks: 2.0,
    histogram_number_of_zeroes: 0.0, histogram_mode: 120.0, histogram_mean: 137.0, histogram_median: 121.0,
    histogram_variance: 73.0, histogram_tendency: 1.0,
  },
  Pathological: {
    'baseline value': 134.0, accelerations: 0.001, fetal_movement: 0.0, uterine_contractions: 0.01,
    light_decelerations: 0.009, severe_decelerations: 0.0, prolongued_decelerations: 0.002,
    abnormal_short_term_variability: 26.0, mean_value_of_short_term_variability: 5.9,
    percentage_of_time_with_abnormal_long_term_variability: 0.0, mean_value_of_long_term_variability: 0.0,
    histogram_width: 150.0, histogram_min: 50.0, histogram_max: 200.0, histogram_number_of_peaks: 5.0,
    histogram_number_of_zeroes: 3.0, histogram_mode: 76.0, histogram_mean: 107.0, histogram_median: 107.0,
    histogram_variance: 170.0, histogram_tendency: 0.0,
  },
}

export const ALL_FIELDS = FEATURE_GROUPS.flatMap((g) => g.fields)
