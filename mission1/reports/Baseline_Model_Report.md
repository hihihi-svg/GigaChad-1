# Mission 1 – Baseline Model Results

## Model Evaluation

**Dataset:** Team 11
**Original records:** 2000
**Rows removed:** 5
**Remaining records:** 1995
**Training-validation split:** 80:20

| Model | Validation MAE |
|---|---:|
| Mean baseline | 60.26 days |
| Linear regression | 39.27 days |
| Neural network (32, 32) | 17.22 days |

## Observations

- The mean baseline provides the simplest reference for prediction performance.
- Linear regression considerably improves upon the mean baseline.
- The neural network achieves the lowest validation MAE of 17.22 days.
- The neural network captures relationships between input features and battery life that the linear model may not capture effectively.

## Note on Feature Normalisation

As specified in Mission 1, the starter training script was executed without input feature normalisation. The input features were therefore used in their original numerical scales, with the normalisation parameters set to zero mean and unit standard deviation.

In Mission 2, feature normalisation was implemented using Z-score standardisation. The mean and standard deviation were calculated exclusively from the training data and applied to the input features.

Although the neural network architecture remained the same (5 → 32 → 32 → 1), introducing feature normalisation improved the validation MAE from 17.22 days to 6.48 days. This demonstrated the importance of feature scaling in neural-network training.

## Conclusion

The initial neural network achieved a validation MAE of 17.22 days and outperformed both baseline models. This result served as the reference for Mission 2, where feature normalisation was introduced and evaluated to improve model performance.