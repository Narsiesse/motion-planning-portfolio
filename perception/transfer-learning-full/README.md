# Transfer Learning and LSTM — Full Dataset

The same transfer-learning and LSTM steering recipe as the capped run, at full dataset scale: frozen ResNet50 features over all 8036 frames, with 1590 validation windows.

Result: LSTM sequence RMSE was 0.10881477175333076, against single-frame head RMSE of 0.11466468693024681 and a predict-the-mean RMSE of 0.1339954088724595.

Entry point: `transfer-full.ipynb`.
