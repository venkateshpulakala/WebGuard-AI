import numpy as np
from sklearn.preprocessing import MinMaxScaler


class VAEPreprocessor:

    def __init__(self):
        self.scaler = MinMaxScaler()

    def fit_transform(self, features_list):

        feature_values = np.array([
            list(features.values())
            for features in features_list
        ], dtype=float)

        return self.scaler.fit_transform(feature_values)

    def transform(self, features):

        feature_values = np.array(
            list(features.values()),
            dtype=float
        ).reshape(1, -1)

        return self.scaler.transform(feature_values)