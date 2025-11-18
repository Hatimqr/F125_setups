from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
import pandas as pd




# a function to put labels on the principle components
def label_eigen(eigenvectors):
    setup_cols =  [
        'front_wing',
        'rear_wing',
        'diff_on_throttle',
        'diff_off_throttle',
        'engine_braking',
        'front_camber',
        'rear_camber',
        'front_toe',
        'rear_toe',
        'front_suspension',
        'rear_suspension',
        'front_anti_roll_bar',
        'rear_anti_roll_bar',
        'front_ride_height',
        'rear_ride_height',
        'brake_pressure',
        'front_brake_bias',
        'tyre_pressure_fr',
        'tyre_pressure_fl',
        'tyre_pressure_rr',
        'tyre_pressure_rl',
    ]

    return pd.DataFrame(eigenvectors, columns=setup_cols, index = [f'PC{i+1}' for i in range(eigenvectors.shape[0])])


def label_principal_components(X_pca):
    return pd.DataFrame(X_pca, columns = [f'PC{i+1}' for i in range(X_pca.shape[1])])


# define a function that takes X and returns its first k principal components along with the explained variance ratio and the eigenvectors corresponding to the principal components
def pca(X, k=2):
    X = StandardScaler().fit_transform(X)
    pca = PCA(n_components=k)
    X_pca = pca.fit_transform(X)

    explained_var_ratio = pca.explained_variance_ratio_

    for i in range(k):
        print(f"PC{i+1}: {explained_var_ratio[i]*100:.2f}%")
    return label_principal_components(X_pca), label_eigen(pca.components_)