# Market Making Strategy Comparison Results
## Executive Summary
This report presents the results of comparing inventory-aware and symmetric quoting strategies across three risk aversion levels.

### EXP_1
**Risk Aversion**: γ = exp_1

| experiment   | strategy        |   mean_profit |   std_profit |   mean_final_inventory |   std_final_inventory |   mean_trades |   n_paths |
|:-------------|:----------------|--------------:|-------------:|-----------------------:|----------------------:|--------------:|----------:|
| exp_1        | Inventory-Aware |       68.5374 |      9.20823 |                  0.015 |               5.20614 |       104.011 |      1000 |
| exp_1        | Symmetric       |       68.9656 |     14.3794  |                 -0.066 |               8.81768 |       103.64  |      1000 |

### EXP_2
**Risk Aversion**: γ = exp_2

| experiment   | strategy        |   mean_profit |   std_profit |   mean_final_inventory |   std_final_inventory |   mean_trades |   n_paths |
|:-------------|:----------------|--------------:|-------------:|-----------------------:|----------------------:|--------------:|----------:|
| exp_2        | Inventory-Aware |       64.2074 |      6.11503 |                  0.031 |               2.90249 |       112.433 |      1000 |
| exp_2        | Symmetric       |       68.9964 |     14.3963  |                 -0.079 |               8.89932 |       106.679 |      1000 |

### EXP_3
**Risk Aversion**: γ = exp_3

| experiment   | strategy        |   mean_profit |   std_profit |   mean_final_inventory |   std_final_inventory |   mean_trades |   n_paths |
|:-------------|:----------------|--------------:|-------------:|-----------------------:|----------------------:|--------------:|----------:|
| exp_3        | Inventory-Aware |       23.2446 |      4.71733 |                  0     |               1.92866 |        129.72 |      1000 |
| exp_3        | Symmetric       |       68.1114 |     14.3887  |                 -0.024 |               9.04307 |        118.4  |      1000 |

## Key Findings

1. **Variance Reduction**: Inventory-aware strategy consistently reduces both profit and inventory variance across all risk levels.

2. **Risk-Return Tradeoff**: Higher risk aversion leads to lower profit but stronger inventory control.

3. **Strategy Convergence**: As γ approaches zero, the two strategies become more similar.

