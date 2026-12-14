# Tóm tắt Bước A1: Thí nghiệm Chia theo Người dùng (Group Split vs Random Split)

## 1. Đã thay đổi / bổ sung gì?
- Tạo script mới [06_a1_group_split.py](file:///d:/Working/KTDL/DM_Project/06_a1_group_split.py) (không ghi đè bất kỳ kết quả cũ nào).
- Tạo cột `group_id` xấp xỉ hồ sơ từng người trả lời từ **13 cột cá nhân** (`gender`, `age`, `maritalStatus`, `has_children`, `education`, `occupation`, `income`, `car`, `Bar`, `CoffeeHouse`, `CarryAway`, `RestaurantLessThan20`, `Restaurant20To50`) **TRƯỚC khi bỏ cột `car`**, coi `NaN` là một giá trị hợp lệ (`__MISSING__`).
- Sau khi bỏ 74 dòng trùng lặp (12.610 dòng), xác định được đúng **567 hồ sơ người dùng** (trung bình **22,2 dòng/người**, nhỏ nhất 6, lớn nhất 94).
- Đánh giá so sánh **Random Split** vs **Group Split** trên 5 mô hình (`XGBoost`, `CatBoost`, `LightGBM`, `Random Forest`, `Logistic Regression`) với hai giao thức:
  1. **Holdout 80/20 qua 5 seeds (`42, 52, 62, 72, 82`):** `StratifiedShuffleSplit` vs `GroupShuffleSplit`.
  2. **5-Fold Cross-Validation:** `StratifiedKFold` vs `GroupKFold`.
- Toàn bộ tiền xử lý (S2: `SimpleImputer`, Ordinal, `OneHotEncoder`, `StandardScaler`) được `fit` lại độc lập trên tập Train của từng fold/seed.

## 2. Kết quả số chính

### A. Holdout 80/20 (trung bình ± std qua 5 seeds)
| Mô hình | Random Split ROC-AUC | Group Split ROC-AUC (Khách mới) | Chênh lệch AUC | Trùng user (Random vs Group) |
|---|---:|---:|---:|---:|
| XGBoost | `0.8366 ± 0.0040` | `0.7529 ± 0.0196` | `-0.0837` | 560,2 vs **0,0** |
| CatBoost | `0.8318 ± 0.0037` | `0.7558 ± 0.0196` | `-0.0760` | 560,2 vs **0,0** |
| LightGBM | `0.8260 ± 0.0055` | `0.7546 ± 0.0215` | `-0.0714` | 560,2 vs **0,0** |
| Random Forest | `0.8103 ± 0.0050` | **`0.7584 ± 0.0118`** | `-0.0519` | 560,2 vs **0,0** |
| Logistic Regression | `0.7194 ± 0.0075` | `0.7068 ± 0.0159` | `-0.0126` | 560,2 vs **0,0** |

### B. Cross-Validation 5-Fold (`StratifiedKFold` vs `GroupKFold`)
| Mô hình | Random CV ROC-AUC | Group CV ROC-AUC (Khách mới) | Group CV Accuracy | Group CV F1 | Gap AUC (Train−Test, Group) |
|---|---:|---:|---:|---:|---:|
| Random Forest | `0.8174 ± 0.0054` | **`0.7684 ± 0.0167`** | `0.7152 ± 0.0091` | `0.7630 ± 0.0062` | `0.2182` |
| CatBoost | `0.8374 ± 0.0072` | `0.7662 ± 0.0142` | `0.7099 ± 0.0102` | `0.7566 ± 0.0049` | `0.1690` |
| XGBoost | `0.8399 ± 0.0062` | `0.7628 ± 0.0203` | `0.7081 ± 0.0156` | `0.7524 ± 0.0083` | `0.1946` |
| LightGBM | `0.8343 ± 0.0053` | `0.7623 ± 0.0175` | `0.7088 ± 0.0124` | `0.7540 ± 0.0084` | `0.1829` |
| Logistic Regression | `0.7294 ± 0.0047` | `0.7161 ± 0.0237` | `0.6729 ± 0.0141` | `0.7246 ± 0.0108` | `0.0200` |

## 3. Nhận định & Tệp đầu ra
- **Group Split là thước đo chính cho câu hỏi "dự đoán khách hàng mới"**: Khi chia ngẫu nhiên, ~98,8% người dùng (559–560/567) xuất hiện ở cả Train lẫn Test khiến mô hình cây dễ "nhớ" hồ sơ cá nhân, làm AUC tăng giả tạo (~0,83–0,84). Trên khách hoàn toàn mới (`Group Split`), AUC thực tế giảm ~0,06–0,08 xuống vùng **0,753 – 0,768**, đồng thời độ lệch chuẩn (`std`) tăng gấp 3–4 lần (`~0,014–0,021`) và khoảng cách overfit (`Gap_AUC`) lên tới **0,17 – 0,22**.
- **Đầu ra mới:** `outputs/tables/group_split_comparison.csv`, `outputs/tables/group_split_per_seed_details.csv`, `outputs/figures/models/08_group_split_vs_random_split.png`.
