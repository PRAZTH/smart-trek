import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import MinMaxScaler

def get_recommendations(trek_name):
    df = pd.read_csv('data/treks.csv')
    
    # 1. Normalize numbers (Elevation and Difficulty) so they are on the same scale
    scaler = MinMaxScaler()
    df[['difficulty', 'elevation_m']] = scaler.fit_transform(df[['difficulty', 'elevation_m']])
    
    # 2. Compute Cosine Similarity
    # For simplicity, we are comparing Difficulty and Elevation
    features = df[['difficulty', 'elevation_m']]
    sim_matrix = cosine_similarity(features)
    
    # 3. Find the index of the selected trek
    try:
        idx = df[df['name'].str.lower() == trek_name.lower()].index[0]
    except IndexError:
        return []

    # 4. Get top 3 similar treks (excluding the one selected)
    distances = list(enumerate(sim_matrix[idx]))
    distances = sorted(distances, key=lambda x: x[1], reverse=True)
    
    recs = []
    for i in distances[1:4]:  # Skip the first one as it is the trek itself
        recs.append(df.iloc[i[0]].to_dict())
        
    return recs