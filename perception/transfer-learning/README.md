# Transfer Learning and LSTM — Steering Prediction

Frozen ResNet50 features from driving frames feed a sequence model that predicts steering, following the recipe of an ImageNet CNN with its head replaced, its features passed into an LSTM. This run used 4000 frames and 782 validation windows.

Result: LSTM sequence RMSE was 0.13681238920108757, against single-frame head RMSE of 0.14153924895112122 and a predict-the-mean RMSE of 0.15859681732578376.

Entry point: `transfer-learning-lstm-rep.ipynb`.
