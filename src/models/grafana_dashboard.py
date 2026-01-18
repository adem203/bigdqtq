"""
Grafana Dashboard Configuration Generator
- Creates dashboard JSON for Grafana
- Includes all required metrics and visualizations
"""

import json
from pathlib import Path

def create_grafana_dashboard():
    """Create Grafana dashboard JSON"""
    
    dashboard = {
        "dashboard": {
            "title": "Mini Netflix Recommendation System",
            "description": "Real-time recommendation analytics dashboard",
            "tags": ["netflix", "recommendations", "spark", "streaming"],
            "timezone": "browser",
            "panels": [
                # Title Panel
                {
                    "id": 1,
                    "type": "text",
                    "title": "Mini Netflix - Système de Recommandation",
                    "gridPos": {"h": 2, "w": 24, "x": 0, "y": 0},
                    "options": {
                        "text": "# 🎬 Mini Netflix Recommendation System\n**Powered by Apache Spark + Grafana**"
                    }
                },
                
                # Top-level metrics
                {
                    "id": 2,
                    "type": "stat",
                    "title": "Total Ratings",
                    "gridPos": {"h": 4, "w": 6, "x": 0, "y": 2},
                    "targets": [{"refId": "A", "expr": "total_ratings"}]
                },
                {
                    "id": 3,
                    "type": "stat",
                    "title": "Unique Users",
                    "gridPos": {"h": 4, "w": 6, "x": 6, "y": 2},
                    "targets": [{"refId": "A", "expr": "unique_users"}]
                },
                {
                    "id": 4,
                    "type": "stat",
                    "title": "Unique Movies",
                    "gridPos": {"h": 4, "w": 6, "x": 12, "y": 2},
                    "targets": [{"refId": "A", "expr": "unique_movies"}]
                },
                {
                    "id": 5,
                    "type": "stat",
                    "title": "Model RMSE",
                    "gridPos": {"h": 4, "w": 6, "x": 18, "y": 2},
                    "targets": [{"refId": "A", "expr": "model_rmse"}]
                },
                
                # Rating Distribution Chart
                {
                    "id": 6,
                    "type": "histogram",
                    "title": "Rating Distribution",
                    "description": "Histogram of all ratings (0.5 to 5.0 stars)",
                    "gridPos": {"h": 8, "w": 12, "x": 0, "y": 6},
                    "targets": [{"refId": "A", "expr": "rating_distribution"}],
                    "options": {
                        "bucketOffset": 0,
                        "bucketSize": 0.5,
                        "legend": {"showLegend": True}
                    }
                },
                
                # RMSE Evolution
                {
                    "id": 7,
                    "type": "timeseries",
                    "title": "Model RMSE Evolution",
                    "description": "RMSE metric over time during training",
                    "gridPos": {"h": 8, "w": 12, "x": 12, "y": 6},
                    "targets": [{"refId": "A", "expr": "rmse_evolution"}],
                    "options": {
                        "legend": {"showLegend": True, "placement": "bottom"},
                        "tooltip": {"mode": "multi"}
                    }
                },
                
                # Top Movies Table
                {
                    "id": 8,
                    "type": "table",
                    "title": "Top 10 Highest Rated Movies",
                    "description": "Movies with highest average rating",
                    "gridPos": {"h": 8, "w": 12, "x": 0, "y": 14},
                    "targets": [{"refId": "A", "expr": "top_rated_movies"}],
                    "options": {
                        "showHeader": True,
                        "sortBy": []
                    }
                },
                
                # User Activity
                {
                    "id": 9,
                    "type": "timeseries",
                    "title": "Ratings Per Minute (Streaming)",
                    "description": "Real-time rating ingestion rate",
                    "gridPos": {"h": 8, "w": 12, "x": 12, "y": 14},
                    "targets": [{"refId": "A", "expr": "ratings_per_minute"}],
                    "options": {
                        "legend": {"showLegend": True, "placement": "bottom"}
                    }
                },
                
                # User Similarity Heatmap data
                {
                    "id": 10,
                    "type": "heatmap",
                    "title": "User Similarity Heatmap (Top 50 Users)",
                    "description": "Cosine similarity between users based on rating patterns",
                    "gridPos": {"h": 10, "w": 24, "x": 0, "y": 22},
                    "targets": [{"refId": "A", "expr": "user_similarity_matrix"}],
                    "options": {
                        "calculate": False,
                        "cellGap": 1,
                        "cellRadius": 2,
                        "color": {
                            "mode": "scheme",
                            "scheme": "Viridis"
                        },
                        "exemplars": {"color": "rgba(255,0,255,0.7)"}
                    }
                },
                
                # Recommendations Table
                {
                    "id": 11,
                    "type": "table",
                    "title": "Sample User Recommendations",
                    "description": "Top 5 movie recommendations per user (ALS Model)",
                    "gridPos": {"h": 8, "w": 24, "x": 0, "y": 32},
                    "targets": [{"refId": "A", "expr": "user_recommendations"}],
                    "options": {
                        "showHeader": True,
                        "sortBy": [{"displayName": "userId"}]
                    }
                },
                
                # Active Users
                {
                    "id": 12,
                    "type": "timeseries",
                    "title": "Active Users (Streaming)",
                    "description": "Number of unique users rating per minute",
                    "gridPos": {"h": 6, "w": 12, "x": 0, "y": 40},
                    "targets": [{"refId": "A", "expr": "active_users_per_minute"}],
                    "options": {
                        "legend": {"showLegend": True},
                        "tooltip": {"mode": "multi"}
                    }
                },
                
                # Average Rating Trend
                {
                    "id": 13,
                    "type": "timeseries",
                    "title": "Average Rating Trend (Streaming)",
                    "description": "Average rating per minute in real-time stream",
                    "gridPos": {"h": 6, "w": 12, "x": 12, "y": 40},
                    "targets": [{"refId": "A", "expr": "avg_rating_per_minute"}],
                    "options": {
                        "legend": {"showLegend": True},
                        "tooltip": {"mode": "multi"}
                    }
                }
            ],
            "schemaVersion": 38,
            "version": 0,
            "refresh": "30s",
            "time": {
                "from": "now-1h",
                "to": "now"
            },
            "timepicker": {
                "refresh_intervals": ["10s", "30s", "1m", "5m", "15m", "30m", "1h"]
            }
        },
        "overwrite": True
    }
    
    return dashboard

def save_dashboard_json(output_path):
    """Save dashboard JSON to file"""
    dashboard = create_grafana_dashboard()
    
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, 'w') as f:
        json.dump(dashboard, f, indent=2)
    
    print(f"✅ Dashboard JSON saved to {output_path}")
    
    return output_path

if __name__ == "__main__":
    output = "grafana/mini-netflix-dashboard.json"
    save_dashboard_json(output)
