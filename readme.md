# F1 25 Setup Optimization Project

## 🎯 Project Goal
The primary goal of this project is to identify optimal F1 25 setups for each track and explain *why* they are effective. We aim to achieve this by:
1.  **Analyzing Characteristics:** Examining the features of the fastest setups in relation to specific track characteristics (e.g., downforce requirements, straight lengths).
2.  **Input Differentiation:** Distinguishing between different driving inputs (Wheel vs. Controller) to determine if they require distinct setup philosophies or if data can be combined.
3.  **Quantifying Impact:** Measuring the sensitivity of lap times to individual setup parameters (e.g., "What is the cost of +1 rear wing click?").

## 🚀 Current Progress
- **Data Collection:**
  - Scraper implemented (`src/data_collection/scraper.py`) to gather setup data.
  - Track features defined (`src/data_collection/track_features.py`).
- **Data Engineering:**
  - Cleaning and preprocessing pipelines established (`src/data_collection/cleaning.py`, `data_engineering.ipynb`).
- **Analysis:**
  - **Dimensionality Reduction:** PCA and t-SNE techniques implemented (`src/analysis/dimension_reduction.py`) to visualize setup clusters.
  - **Input Comparison:** Initial analysis (`src/analysis/wheel_vs_controller.py`, `analysis/controler_vs_wheel.ipynb`) to check if Wheel and Controller datasets should be filtered separately or combined.
  - **Best Setups:** Exploratory analysis on identifying "Best Setups" initiated (`analysis/find_the best_setup.ipynb`).

---

## 🛠 Technical Approach & Methodology

### 1. Technique: Dimensionality Reduction (PCA / t-SNE)

#### 🏁 **The F1 Question:** "Finding the Setup Philosophy"

**The Problem:** Your setup has 20+ parameters (wings, suspension, tyres, etc.). You can't visualize a 20-dimensional space. We need to squash that down to 2D to *see* the pattern. Are all the fast laps clustered together? Are there two *different* philosophies that achieve the same lap time?

**The Technical Method:**

1. **Isolate Setup Vectors:** Create a new DataFrame `X_setups` containing *only* the numeric setup parameters.
2. **Standardize:** You must scale your data. A "+1" to `front_wing` (1-50) is not the same as a "+1" to `brake_pressure` (80-100). Use `StandardScaler` from `sklearn`.
3. **Apply PCA:** Run Principal Component Analysis (`sklearn.decomposition.PCA`). This will find the main "axes" of variation.
   * For example, **PC1** (Principal Component 1) might be an axis representing "Overall Downforce vs. Drag" (high wings, low ride height vs. low wings, high ride height).
   * **PC2** might be "Mechanical Grip" (soft suspension, diff settings vs. stiff setup).
4. **Visualize with t-SNE:** While PCA is good, t-SNE (`sklearn.manifold.TSNE`) is often better for visualizing high-D clusters. Use it to plot your setups in 2D.
5. **The Payoff:** Color-code your t-SNE plot using your `is_fast_setup` column (or even better, a continuous color scale based on `lap_time_sec`). You will *visually* see if the fast laps (the blue dots) all live in one "region" of the setup map.

---

### 2. Technique: Clustering (K-Means / DBSCAN)

#### 🏁 **The F1 Question:** "Identifying Setup 'Families'"

**The Problem:** Your `is_fast_setup` analysis might average together two *completely different* types of fast setups. For example, at Spa, you might have a "low wing, great on straights" family and a "high wing, fast in Sector 2" family that are equally fast.

**The Technical Method:**

1. **Cluster the Fast Setups:** Filter your data for *only* `is_fast_setup == True`.
2. **Run K-Means:** On your standardized `X_setups` data, run K-Means (`sklearn.cluster.KMeans`) with k=2, 3, or 4. This will find "families" of setups.
3. **Analyze the Clusters:** Now you can answer the *real* questions.
   * What is the average `rear_wing` of Cluster 1 vs. Cluster 2?
   * Is Cluster 1 (low wing) primarily used by "Wheel" drivers while Cluster 2 (high wing) is used by "Controller" drivers? (Use `pd.crosstab()`).
   * This is far more insightful than a simple `df.groupby('is_fast_setup').mean()`.

---

### 3. Technique: Sensitivity & Trade-off Analysis

#### 🏁 **The F1 Question:** "The Performance Delta"

**The Problem:** This is the most important question on the pit wall. "If I tell the driver to add +1 click of front wing, how much lap time (delta) do we gain or lose?" This is  **sensitivity analysis** .

**The Technical Method (Sensitivity):**

1. **Normalize Lap Time:** You must do this  *per track* . Create a `delta_to_median` column:
   **Python**

   ```python
   df['delta_to_median'] = df['lap_time_sec'] - df.groupby('track_slug')['lap_time_sec'].transform('median')
   ```
2. **Fit a Model (per track):** Fit a simple **Linear Regression** or, better, a **Random Forest Regressor** for  *each track* .

   * `y = delta_to_median`
   * `X = [setup parameters]`
3. **Read the "Cost":**

   * For Linear Regression, the `model.coef_` for `rear_wing` is literally "for every +1 click of rear wing, you gain/lose X seconds of lap time."
   * For Random Forest, the `model.feature_importances_` tells you **which setup parameter matters most** for lap time  *at that specific track* . You'll see that `rear_wing` is vital at Monza, but `front_suspension` might be vital at Monaco.

**The Technical Method (Trade-off):**
This is the most advanced concept: the  **Pareto Frontier** .

1. **The Setup:** At Spa, you have two competing goals: high top speed (low `rear_wing`) and high cornering speed (high `rear_wing`).
2. **The Plot:** Create a scatter plot for Spa:
   * X-axis: `rear_wing`
   * Y-axis: `top_speed_kmh` (if you can get it from telemetry) or `lap_time_sec`
3. **The Frontier:** You will see a "curve" of the best-performing setups. This is the  **Pareto Frontier** . Any setup on this line is "optimal"—you can't improve one metric (e.g., cornering) without hurting the other (e.g., top speed). The setups *inside* the curve are "sub-optimal" (slower *and* less stable).
4. **The Payoff:** Your analysis can identify the  *set of optimal trade-offs* , not just one "best" setup. This is the definition of a "performance window."


---

### 4. Data Preparation & Merging

Before any analysis, you must create a single, clean "master DataFrame."

1. **Load Datasets:**
   * `setups_df = pd.read_csv("all_setups_data.csv")`
   * `tracks_df = pd.read_csv("track_features.csv")`
2. **Clean Setup Data:**
   * Your most critical step is to  **convert lap times from strings to a numeric type (seconds)** . This is your primary performance metric.
   * Create a helper function:
     **Python**

     ```python
     def convert_time_to_seconds(time_str):
         if pd.isna(time_str):
             return None
         parts = time_str.split(':')
         if len(parts) == 2:
             minutes = float(parts[0])
             seconds = float(parts[1])
             return (minutes * 60) + seconds
         return None # Handle other cases if necessary

     setups_df['lap_time_sec'] = setups_df['lap_time'].apply(convert_time_to_seconds)
     ```
   * Ensure all numeric setup columns (wings, brakes, etc.) are stored as `float` or `int`, not `object`.
3. **Merge DataFrames:**
   * Join your two datasets on the `track_slug` key.
     **Python**

     ```python
     # Assuming your track features file has 'track_slug'
     master_df = pd.merge(setups_df, tracks_df, on='track_slug')
     ```
   * You now have a single, wide DataFrame where each row is a setup, complete with its lap time and the features of the track it was set on.

---

### 5. Exploratory Data Analysis (EDA): "What setups are fast?"

Your goal here is to compare the characteristics of *fast* setups vs. *slow* setups,  **grouped by each track** .

#### A. Define "Fast"

A "fast" lap at Monaco is different from a "fast" lap at Monza. You must normalize this. The best way is to use a percentile cut-off *within* each track.

1. **Find the 10th Percentile (P10) Time for Each Track:**
   **Python**

   ```python
   # Find the P10 (top 10%) lap time for each track
   fast_lap_cutoff = master_df.groupby('track_slug')['lap_time_sec'].transform(lambda x: x.quantile(0.10))
   ```
2. **Create a Target Column:**
   **Python**

   ```python
   master_df['is_fast_setup'] = master_df['lap_time_sec'] <= fast_lap_cutoff
   ```

   You now have a boolean column that flags the "elite" setups for each track.

#### B. Answer the Question

Now you can directly compare the `True` vs. `False` groups.

1. **Visual Analysis (Boxplots):**
   * Pick a track (e.g., `spa`) and a setup parameter (e.g., `rear_wing`).
   * Create a boxplot: `sns.boxplot(data=df[df['track_slug']=='spa'], x='is_fast_setup', y='rear_wing')`
   * This will visually show you if the "fast" setups at Spa (the `True` box) have a statistically different `rear_wing` setting than the "slow" setups (the `False` box).
2. **Correlation Analysis (Heatmaps):**
   * This is the most direct answer. For each track, what is the correlation between lap time and setup parameters?
   * **Python**

     ```python
     # Filter for a single track
     df_spa = master_df[master_df['track_slug'] == 'spa']

     # Select numeric setup columns + lap time
     setup_cols = ['lap_time_sec', 'front_wing', 'rear_wing', 'brake_pressure', ...] 

     # Create the correlation matrix
     spa_corr = df_spa[setup_cols].corr()

     # Plot the heatmap
     sns.heatmap(spa_corr[['lap_time_sec']], annot=True)
     ```
   * This will give you a single column showing the correlation coefficient. A strong **negative** value (e.g.,  **-0.6** ) for `rear_wing` means **more rear wing = lower lap time (faster)** for that track.

---

### 6. Modeling: "Why do these setups work?"

Your goal is to find the relationship:  **Track Features (X) -> Optimal Setup (y)** .

This is a **Multi-Output Regression** problem. You want to see if features like `downforce_level` or `longest_straight_m` can *predict* the `rear_wing` or `front_wing` of a fast setup.

#### A. Create the Modeling Dataset

You have 24 tracks. You need one "target" setup for each. The best target is the  **average of your "fast" setups** .

1. **Filter for Fast Setups:** `df_fast_setups = master_df[master_df['is_fast_setup'] == True]`
2. **Aggregate by Track:**
   **Python**

   ```python
   # Get the average "fast" setup for each track
   # This also keeps the track features (like downforce_level)
   model_df = df_fast_setups.groupby('track_slug').mean(numeric_only=True)

   # Reset index to make 'track_slug' a column
   model_df = model_df.reset_index()
   ```

   You now have a clean  **24-row DataFrame** . This is your modeling dataset.

#### B. Formalize the Model

You will build one model for each setup component you want to predict.

**Example: Predicting `rear_wing`**

* **Features (X):** The track characteristics.
  **Python**

  ```python
  feature_cols = ['downforce_level', 'longest_straight_m', 'num_turns', 
                  'avg_speed_kmh', 'heavy_braking_zones', 'circuit_type']
  X = model_df[feature_cols]
  ```
* **Target (y):** The optimal setup choice.
  **Python**

  ```python
  y = model_df['rear_wing']
  ```

**Cleaning for the Model:**

* You must **One-Hot Encode** your categorical features (like `circuit_type`).
  **Python**

  ```python
  X = pd.get_dummies(X, columns=['circuit_type'], drop_first=True)
  ```

**Model Choice:**

* A **Random Forest Regressor** or **Gradient Boosting Regressor** is an excellent choice. They are powerful, non-linear, and—most importantly—they give you  **feature importances** .

#### C. Answer the "Why"

1. **Train the Model:**
   **Python**

   ```python
   from sklearn.ensemble import RandomForestRegressor

   model_rw = RandomForestRegressor(random_state=42)
   model_rw.fit(X, y)
   ```
2. **Get Feature Importances:**
   **Python**

   ```python
   importances = pd.Series(model_rw.feature_importances_, index=X.columns)
   print(importances.sort_values(ascending=False))
   ```

   This will output a list that *proves* the "why." For example:

   ```
   downforce_level       0.55
   longest_straight_m    0.25
   avg_speed_kmh         0.10
   num_turns             0.05
   ...
   ```

   This result would tell you that the `rear_wing` of a fast setup is  **primarily determined by the track's downforce level and straight-line speed** , which is the exact insight you're looking for. You can then repeat this for `front_wing`, `brake_pressure`, etc.
