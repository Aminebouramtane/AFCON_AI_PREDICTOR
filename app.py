from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
import pandas as pd
import numpy as np
from datetime import datetime
import json
import os
from pathlib import Path

app = Flask(__name__)
CORS(app)

# Data paths
DATA_DIR = Path('data')
MATCHES_FILE = DATA_DIR / 'afcon_country_matches_2000-2025.csv'
FIFA_RANKING_FILE = DATA_DIR / 'Fifa_Ranking_CAF.csv'
MARKET_VALUE_FILE = DATA_DIR / 'Market_Value.csv'

# Global data storage
data_cache = {}

def load_data():
    """Load all datasets"""
    try:
        if 'matches' not in data_cache:
            data_cache['matches'] = pd.read_csv(MATCHES_FILE)
            data_cache['matches']['date'] = pd.to_datetime(data_cache['matches']['date'])
        
        if 'fifa_rankings' not in data_cache:
            data_cache['fifa_rankings'] = pd.read_csv(FIFA_RANKING_FILE)
        
        if 'market_values' not in data_cache:
            data_cache['market_values'] = pd.read_csv(MARKET_VALUE_FILE)
        
        return True
    except Exception as e:
        print(f"Error loading data: {e}")
        return False

@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('index.html')

@app.route('/api/stats/overview')
def stats_overview():
    """Get AFCON-only statistics"""
    load_data()
    matches = data_cache.get('matches')
    fifa = data_cache.get('fifa_rankings')
    market = data_cache.get('market_values')
    
    if matches is None:
        return jsonify({'error': 'Data not loaded'}), 500
    
    # Filter for AFCON matches only
    afcon_matches = matches[matches['tournament'].str.contains('African', case=False, na=False)]
    
    # Calculate stats
    total_matches = len(afcon_matches)
    total_teams = len(set(afcon_matches['home_team'].unique()) | set(afcon_matches['away_team'].unique()))
    date_range = {
        'start': afcon_matches['date'].min().strftime('%Y-%m-%d') if not afcon_matches.empty else 'N/A',
        'end': afcon_matches['date'].max().strftime('%Y-%m-%d') if not afcon_matches.empty else 'N/A'
    }
    
    # Goals statistics
    total_goals = afcon_matches['home_score'].sum() + afcon_matches['away_score'].sum()
    avg_goals_per_match = total_goals / total_matches if total_matches > 0 else 0
    
    return jsonify({
        'total_matches': int(total_matches),
        'total_teams': int(total_teams),
        'total_goals': int(total_goals),
        'avg_goals_per_match': round(avg_goals_per_match, 2),
        'date_range': date_range,
        'dataset_sizes': {
            'afcon_matches': len(afcon_matches),
            'all_matches': len(matches),
            'fifa_rankings': len(fifa) if fifa is not None else 0,
            'market_values': len(market) if market is not None else 0
        }
    })

@app.route('/api/stats/top-teams')
def top_teams():
    """Get top performing teams in AFCON"""
    load_data()
    matches = data_cache.get('matches')
    
    if matches is None:
        return jsonify({'error': 'Data not loaded'}), 500
    
    # Filter for AFCON matches only
    afcon_matches = matches[matches['tournament'].str.contains('African', case=False, na=False)]
    
    # Calculate wins for each team in AFCON
    teams_stats = {}
    
    for _, match in afcon_matches.iterrows():
        home_team = match['home_team']
        away_team = match['away_team']
        home_score = match['home_score']
        away_score = match['away_score']
        
        # Initialize teams
        if home_team not in teams_stats:
            teams_stats[home_team] = {'wins': 0, 'draws': 0, 'losses': 0, 'goals_for': 0, 'goals_against': 0}
        if away_team not in teams_stats:
            teams_stats[away_team] = {'wins': 0, 'draws': 0, 'losses': 0, 'goals_for': 0, 'goals_against': 0}
        
        # Update stats
        teams_stats[home_team]['goals_for'] += home_score
        teams_stats[home_team]['goals_against'] += away_score
        teams_stats[away_team]['goals_for'] += away_score
        teams_stats[away_team]['goals_against'] += home_score
        
        if home_score > away_score:
            teams_stats[home_team]['wins'] += 1
            teams_stats[away_team]['losses'] += 1
        elif away_score > home_score:
            teams_stats[away_team]['wins'] += 1
            teams_stats[home_team]['losses'] += 1
        else:
            teams_stats[home_team]['draws'] += 1
            teams_stats[away_team]['draws'] += 1
    
    # Convert to list and calculate win rate
    teams_list = []
    for team, stats in teams_stats.items():
        total_games = stats['wins'] + stats['draws'] + stats['losses']
        if total_games < 5:  # Filter out teams with less than 5 AFCON matches
            continue
            
        points = stats['wins'] * 3 + stats['draws']
        win_rate = (stats['wins'] / total_games * 100) if total_games > 0 else 0
        
        teams_list.append({
            'team': team,
            'wins': stats['wins'],
            'draws': stats['draws'],
            'losses': stats['losses'],
            'total_games': total_games,
            'goals_for': stats['goals_for'],
            'goals_against': stats['goals_against'],
            'goal_difference': stats['goals_for'] - stats['goals_against'],
            'points': points,
            'win_rate': round(win_rate, 1)
        })
    
    # Sort by points, then goal difference
    teams_list.sort(key=lambda x: (x['points'], x['goal_difference']), reverse=True)
    
    return jsonify({
        'teams': teams_list[:30]  # Top 30 African teams
    })

@app.route('/api/stats/recent-matches')
def recent_matches():
    """Get recent AFCON matches"""
    load_data()
    matches = data_cache.get('matches')
    
    if matches is None:
        return jsonify({'error': 'Data not loaded'}), 500
    
    # Filter for AFCON matches
    afcon_matches = matches[matches['tournament'].str.contains('African', case=False, na=False)]
    
    # Get last 50 AFCON matches
    recent = afcon_matches.sort_values('date', ascending=False).head(50)
    
    matches_list = []
    for _, match in recent.iterrows():
        matches_list.append({
            'date': match['date'].strftime('%Y-%m-%d'),
            'home_team': match['home_team'],
            'away_team': match['away_team'],
            'home_score': int(match['home_score']),
            'away_score': int(match['away_score']),
            'tournament': match['tournament']
        })
    
    return jsonify({'matches': matches_list})

@app.route('/api/stats/goals-timeline')
def goals_timeline():
    """Get AFCON goals scored over time"""
    load_data()
    matches = data_cache.get('matches')
    
    if matches is None:
        return jsonify({'error': 'Data not loaded'}), 500
    
    # Filter for AFCON matches
    afcon_matches = matches[matches['tournament'].str.contains('African', case=False, na=False)]
    
    # Group by year and calculate average goals
    afcon_matches['year'] = afcon_matches['date'].dt.year
    yearly_stats = afcon_matches.groupby('year').agg({
        'home_score': 'sum',
        'away_score': 'sum',
        'date': 'count'
    }).reset_index()
    
    yearly_stats['total_goals'] = yearly_stats['home_score'] + yearly_stats['away_score']
    yearly_stats['avg_goals'] = yearly_stats['total_goals'] / yearly_stats['date']
    yearly_stats['matches'] = yearly_stats['date']
    
    timeline = []
    for _, row in yearly_stats.iterrows():
        timeline.append({
            'year': int(row['year']),
            'total_goals': int(row['total_goals']),
            'avg_goals': round(row['avg_goals'], 2),
            'matches': int(row['matches'])
        })
    
    return jsonify({'timeline': timeline})

@app.route('/api/fifa/rankings')
def fifa_rankings():
    """Get current FIFA rankings"""
    load_data()
    fifa = data_cache.get('fifa_rankings')
    
    if fifa is None:
        return jsonify({'error': 'FIFA rankings not loaded'}), 500
    
    # Convert to list
    rankings = fifa.head(30).to_dict('records')
    
    return jsonify({'rankings': rankings})

@app.route('/api/market/values')
def market_values():
    """Get market values"""
    load_data()
    market = data_cache.get('market_values')
    
    if market is None:
        return jsonify({'error': 'Market values not loaded'}), 500
    
    # Convert to list
    values = market.head(30).to_dict('records')
    
    return jsonify({'values': values})

@app.route('/api/predict/match', methods=['POST'])
def predict_match():
    """Predict match outcome with enhanced ML model"""
    data = request.json
    home_team = data.get('home_team')
    away_team = data.get('away_team')
    
    load_data()
    matches = data_cache.get('matches')
    fifa = data_cache.get('fifa_rankings')
    market = data_cache.get('market_values')
    
    if matches is None:
        return jsonify({'error': 'Data not loaded'}), 500
    
    # Get head-to-head record
    h2h = matches[
        ((matches['home_team'] == home_team) & (matches['away_team'] == away_team)) |
        ((matches['home_team'] == away_team) & (matches['away_team'] == home_team))
    ]
    
    # Calculate team statistics
    home_stats = calculate_team_stats(matches, home_team)
    away_stats = calculate_team_stats(matches, away_team)
    
    # Get FIFA rankings if available
    home_fifa_rank = 1000  # Default
    away_fifa_rank = 1000
    
    if fifa is not None:
        fifa_home = fifa[fifa['country_full'].str.contains(home_team, case=False, na=False)]
        fifa_away = fifa[fifa['country_full'].str.contains(away_team, case=False, na=False)]
        
        if not fifa_home.empty:
            home_fifa_rank = fifa_home.iloc[0].get('rank', 1000)
        if not fifa_away.empty:
            away_fifa_rank = fifa_away.iloc[0].get('rank', 1000)
    
    # Get market values if available
    home_market = 0
    away_market = 0
    
    if market is not None and 'country' in market.columns and 'market_value' in market.columns:
        # Aggregate market values by country if individual player data
        if 'player' in market.columns:
            market_agg = market.groupby('country')['market_value'].count()  # Count as proxy
            home_market = market_agg.get(home_team, 0)
            away_market = market_agg.get(away_team, 0)
        else:
            market_home = market[market['country'].str.contains(home_team, case=False, na=False)]
            market_away = market[market['country'].str.contains(away_team, case=False, na=False)]
            
            if not market_home.empty:
                home_market = market_home.iloc[0].get('market_value', 0)
            if not market_away.empty:
                away_market = market_away.iloc[0].get('market_value', 0)
    
    # Enhanced prediction algorithm
    home_win_prob = 33.3
    draw_prob = 33.3
    away_win_prob = 33.3
    
    # Factor 1: Head-to-head history (40% weight)
    if len(h2h) > 0:
        home_wins = len(h2h[(h2h['home_team'] == home_team) & (h2h['home_score'] > h2h['away_score'])]) + \
                    len(h2h[(h2h['away_team'] == home_team) & (h2h['away_score'] > h2h['home_score'])])
        
        away_wins = len(h2h[(h2h['away_team'] == away_team) & (h2h['away_score'] > h2h['home_score'])]) + \
                    len(h2h[(h2h['home_team'] == away_team) & (h2h['home_score'] > h2h['away_score'])])
        
        draws = len(h2h[h2h['home_score'] == h2h['away_score']])
        total_h2h = len(h2h)
        
        h2h_home_prob = (home_wins / total_h2h) * 100 * 0.4
        h2h_draw_prob = (draws / total_h2h) * 100 * 0.4
        h2h_away_prob = (away_wins / total_h2h) * 100 * 0.4
    else:
        h2h_home_prob = 13.3
        h2h_draw_prob = 13.3
        h2h_away_prob = 13.3
        home_wins = 0
        draws = 0
        away_wins = 0
        total_h2h = 0
    
    # Factor 2: Overall form (30% weight)
    home_form = home_stats['win_rate']
    away_form = away_stats['win_rate']
    total_form = home_form + away_form + 20  # Add 20 for draws
    
    form_home_prob = (home_form / total_form) * 100 * 0.3
    form_draw_prob = (20 / total_form) * 100 * 0.3
    form_away_prob = (away_form / total_form) * 100 * 0.3
    
    # Factor 3: FIFA ranking (15% weight)
    rank_diff = away_fifa_rank - home_fifa_rank  # Lower rank is better
    rank_home_prob = (50 + rank_diff / 20) * 0.15
    rank_away_prob = (50 - rank_diff / 20) * 0.15
    rank_draw_prob = 5
    
    # Factor 4: Market value (15% weight)
    if home_market + away_market > 0:
        market_home_prob = (home_market / (home_market + away_market)) * 100 * 0.15
        market_away_prob = (away_market / (home_market + away_market)) * 100 * 0.15
        market_draw_prob = 5
    else:
        market_home_prob = 5
        market_away_prob = 5
        market_draw_prob = 5
    
    # Combine all factors
    home_win_prob = h2h_home_prob + form_home_prob + rank_home_prob + market_home_prob
    draw_prob = h2h_draw_prob + form_draw_prob + rank_draw_prob + market_draw_prob
    away_win_prob = h2h_away_prob + form_away_prob + rank_away_prob + market_away_prob
    
    # Normalize to 100%
    total = home_win_prob + draw_prob + away_win_prob
    home_win_prob = (home_win_prob / total) * 100
    draw_prob = (draw_prob / total) * 100
    away_win_prob = (away_win_prob / total) * 100
    
    # Home advantage boost
    home_win_prob += 5
    draw_prob -= 2.5
    away_win_prob -= 2.5
    
    # Determine prediction
    max_prob = max(home_win_prob, draw_prob, away_win_prob)
    
    if home_win_prob == max_prob:
        prediction = f"{home_team} wins"
        confidence = home_win_prob
    elif away_win_prob == max_prob:
        prediction = f"{away_team} wins"
        confidence = away_win_prob
    else:
        prediction = "Draw"
        confidence = draw_prob
    
    # Predicted score based on goal statistics
    home_avg_goals = home_stats['avg_goals_scored']
    away_avg_goals = away_stats['avg_goals_scored']
    
    predicted_home_score = round(home_avg_goals * 0.7 + away_stats['avg_goals_conceded'] * 0.3)
    predicted_away_score = round(away_avg_goals * 0.7 + home_stats['avg_goals_conceded'] * 0.3)
    
    return jsonify({
        'prediction': prediction,
        'confidence': round(confidence, 1),
        'home_win_probability': round(home_win_prob, 1),
        'draw_probability': round(draw_prob, 1),
        'away_win_probability': round(away_win_prob, 1),
        'predicted_score': f"{predicted_home_score}-{predicted_away_score}",
        'historical_matches': total_h2h,
        'h2h_record': {
            'home_wins': home_wins,
            'draws': draws,
            'away_wins': away_wins
        },
        'team_stats': {
            'home': {
                'form': round(home_form, 1),
                'fifa_rank': int(home_fifa_rank),
                'market_value': f"{home_market}M€" if home_market > 0 else 'N/A'
            },
            'away': {
                'form': round(away_form, 1),
                'fifa_rank': int(away_fifa_rank),
                'market_value': f"{away_market}M€" if away_market > 0 else 'N/A'
            }
        }
    })

def calculate_team_stats(matches, team):
    """Calculate comprehensive team statistics"""
    team_matches = matches[
        (matches['home_team'] == team) | (matches['away_team'] == team)
    ]
    
    if len(team_matches) == 0:
        return {
            'win_rate': 33.3,
            'avg_goals_scored': 1.0,
            'avg_goals_conceded': 1.0
        }
    
    wins = 0
    goals_scored = 0
    goals_conceded = 0
    
    for _, match in team_matches.iterrows():
        if match['home_team'] == team:
            goals_scored += match['home_score']
            goals_conceded += match['away_score']
            if match['home_score'] > match['away_score']:
                wins += 1
        else:
            goals_scored += match['away_score']
            goals_conceded += match['home_score']
            if match['away_score'] > match['home_score']:
                wins += 1
    
    total = len(team_matches)
    
    return {
        'win_rate': (wins / total) * 100,
        'avg_goals_scored': goals_scored / total,
        'avg_goals_conceded': goals_conceded / total
    }

@app.route('/api/teams/list')
def teams_list():
    """Get list of all teams"""
    load_data()
    matches = data_cache.get('matches')
    
    if matches is None:
        return jsonify({'error': 'Data not loaded'}), 500
    
    teams = sorted(list(set(matches['home_team'].unique()) | set(matches['away_team'].unique())))
    
    return jsonify({'teams': teams})

@app.route('/api/other/overview')
def other_tournaments_overview():
    """Get non-AFCON tournament statistics"""
    load_data()
    matches = data_cache.get('matches')
    
    if matches is None:
        return jsonify({'error': 'Data not loaded'}), 500
    
    # Filter for non-AFCON matches
    other_matches = matches[~matches['tournament'].str.contains('African', case=False, na=False)]
    
    total_matches = len(other_matches)
    total_goals = other_matches['home_score'].sum() + other_matches['away_score'].sum()
    avg_goals = total_goals / total_matches if total_matches > 0 else 0
    
    return jsonify({
        'total_matches': int(total_matches),
        'total_goals': int(total_goals),
        'avg_goals_per_match': round(avg_goals, 2)
    })

@app.route('/api/other/tournaments')
def other_tournaments_breakdown():
    """Get breakdown of non-AFCON tournaments"""
    load_data()
    matches = data_cache.get('matches')
    
    if matches is None:
        return jsonify({'error': 'Data not loaded'}), 500
    
    # Filter for non-AFCON matches
    other_matches = matches[~matches['tournament'].str.contains('African', case=False, na=False)]
    
    # Group by tournament
    tournament_stats = other_matches.groupby('tournament').agg({
        'date': 'count',
        'home_score': 'sum',
        'away_score': 'sum'
    }).reset_index()
    
    tournament_stats['total_goals'] = tournament_stats['home_score'] + tournament_stats['away_score']
    tournament_stats['avg_goals'] = tournament_stats['total_goals'] / tournament_stats['date']
    tournament_stats = tournament_stats.rename(columns={'date': 'matches'})
    
    # Sort by number of matches
    tournament_stats = tournament_stats.sort_values('matches', ascending=False)
    
    tournaments = []
    for _, row in tournament_stats.head(20).iterrows():
        tournaments.append({
            'tournament': row['tournament'],
            'matches': int(row['matches']),
            'goals': int(row['total_goals']),
            'avg_goals': round(row['avg_goals'], 2)
        })
    
    return jsonify({'tournaments': tournaments})

@app.route('/api/other/recent-matches')
def other_recent_matches():
    """Get recent non-AFCON matches"""
    load_data()
    matches = data_cache.get('matches')
    
    if matches is None:
        return jsonify({'error': 'Data not loaded'}), 500
    
    # Filter for non-AFCON matches
    other_matches = matches[~matches['tournament'].str.contains('African', case=False, na=False)]
    
    # Get last 50 matches
    recent = other_matches.sort_values('date', ascending=False).head(50)
    
    matches_list = []
    for _, match in recent.iterrows():
        matches_list.append({
            'date': match['date'].strftime('%Y-%m-%d'),
            'home_team': match['home_team'],
            'away_team': match['away_team'],
            'home_score': int(match['home_score']),
            'away_score': int(match['away_score']),
            'tournament': match['tournament']
        })
    
    return jsonify({'matches': matches_list})

@app.route('/api/afcon2025/favorites')
def afcon2025_favorites():
    """Get AFCON 2025 tournament favorites - African teams only"""
    load_data()
    matches = data_cache.get('matches')
    fifa = data_cache.get('fifa_rankings')
    market = data_cache.get('market_values')
    
    if matches is None:
        return jsonify({'error': 'Data not loaded'}), 500
    
    # Filter for AFCON matches ONLY
    afcon_matches = matches[matches['tournament'].str.contains('African', case=False, na=False)]
    
    # Get only teams that have played in AFCON
    afcon_teams = sorted(list(set(afcon_matches['home_team'].unique()) | set(afcon_matches['away_team'].unique())))
    
    team_scores = []
    
    for team in afcon_teams:
        # Calculate stats based on AFCON matches only
        team_afcon_matches = afcon_matches[
            (afcon_matches['home_team'] == team) | (afcon_matches['away_team'] == team)
        ]
        
        if len(team_afcon_matches) == 0:
            continue
            
        # Calculate AFCON-specific stats
        wins = 0
        goals_scored = 0
        goals_conceded = 0
        
        for _, match in team_afcon_matches.iterrows():
            if match['home_team'] == team:
                goals_scored += match['home_score']
                goals_conceded += match['away_score']
                if match['home_score'] > match['away_score']:
                    wins += 1
            else:
                goals_scored += match['away_score']
                goals_conceded += match['home_score']
                if match['away_score'] > match['home_score']:
                    wins += 1
        
        total = len(team_afcon_matches)
        win_rate = (wins / total) * 100
        avg_goals = goals_scored / total
        
        # Get FIFA ranking (African teams only)
        fifa_score = 50
        if fifa is not None:
            fifa_team = fifa[fifa['country_full'].str.contains(team, case=False, na=False, regex=False)]
            if not fifa_team.empty:
                rank = fifa_team.iloc[0].get('rank', 100)
                fifa_score = max(0, 100 - rank)
        
        # Get market value (for African teams)
        market_score = 0
        if market is not None and 'country' in market.columns:
            if 'player' in market.columns:
                market_agg = market.groupby('country')['market_value'].count()
                player_count = market_agg.get(team, 0)
                market_score = min(player_count / 2, 100)
        
        # Calculate overall score (emphasize AFCON performance)
        overall_score = (
            win_rate * 0.5 +  # 50% AFCON win rate
            fifa_score * 0.30 +  # 30% FIFA ranking
            market_score * 0.10 +  # 10% market value
            (avg_goals * 10) * 0.10  # 10% goal scoring
        )
        
        # Debug for Morocco
        if 'Morocco' in team:
            print(f"\n=== FAVORITES MOROCCO DEBUG ===")
            print(f"Team: {team}")
            print(f"Matches: {total}")
            print(f"Wins: {wins}, Win rate: {win_rate:.2f}%")
            print(f"Goals scored: {goals_scored}, Avg goals: {avg_goals:.2f}")
            print(f"FIFA score: {fifa_score:.2f}")
            print(f"Market score: {market_score:.2f}")
            print(f"Overall score: {overall_score:.2f}")
            print(f"Breakdown:")
            print(f"  - Win rate contribution: {win_rate * 0.5:.2f}")
            print(f"  - FIFA contribution: {fifa_score * 0.30:.2f}")
            print(f"  - Market contribution: {market_score * 0.10:.2f}")
            print(f"  - Goals contribution: {(avg_goals * 10) * 0.10:.2f}")
            print("===============================\n")
        
        team_scores.append({
            'team': team,
            'win_chance': round(overall_score, 1),
            'form': round(win_rate, 1),
            'afcon_matches': total,
            'recent_form': 'Excellent' if win_rate > 60 else 'Good' if win_rate > 45 else 'Average'
        })
    
    # Sort by overall score
    team_scores.sort(key=lambda x: x['win_chance'], reverse=True)
    
    # Debug: Print top 5 teams
    print("\n=== FAVORITES DEBUG ===")
    for i, t in enumerate(team_scores[:5]):
        print(f"{i+1}. {t['team']}: {t['win_chance']}% (matches: {t['afcon_matches']})")
    print("=======================\n")
    
    # Top 5 favorites
    favorites = team_scores[:5]
    
    # Dark horses (good teams but not in top 5, more lenient criteria)
    dark_horses = []
    for t in team_scores[5:20]:
        if t['win_chance'] > 35 and t['afcon_matches'] >= 5:  # More lenient threshold
            dark_horses.append(t)
    
    # If still no dark horses, get next 3 teams regardless
    if len(dark_horses) == 0 and len(team_scores) > 5:
        dark_horses = team_scores[5:8]
    else:
        dark_horses = dark_horses[:3]
    
    # Top scorer candidates (high goal-scoring rate in AFCON)
    scorer_candidates = []
    for team in afcon_teams:
        team_afcon_matches = afcon_matches[
            (afcon_matches['home_team'] == team) | (afcon_matches['away_team'] == team)
        ]
        
        if len(team_afcon_matches) < 5:  # Reduced from 10 to 5 matches
            continue
            
        goals_scored = 0
        for _, match in team_afcon_matches.iterrows():
            if match['home_team'] == team:
                goals_scored += match['home_score']
            else:
                goals_scored += match['away_score']
        
        avg_goals = goals_scored / len(team_afcon_matches)
        
        if avg_goals > 1.2:  # Lowered threshold from 1.3 to 1.2
            scorer_candidates.append({
                'team': team,
                'avg_goals': round(avg_goals, 2),
                'total_goals': goals_scored,
                'matches': len(team_afcon_matches),
                'label': f"{round(avg_goals, 1)} goals/game"
            })
    
    scorer_candidates.sort(key=lambda x: x['avg_goals'], reverse=True)
    
    return jsonify({
        'favorites': favorites,
        'dark_horses': dark_horses,
        'top_scorers': scorer_candidates[:5]
    })

@app.route('/api/afcon2025/knockout')
def afcon2025_knockout():
    """Generate knockout stage predictions based on top teams - USES FAVORITES SCORES"""
    load_data()
    matches = data_cache.get('matches')
    fifa = data_cache.get('fifa_rankings')
    market = data_cache.get('market_values')
    
    if matches is None:
        return jsonify({'error': 'Data not loaded'}), 500
    
    # Filter for AFCON matches only
    afcon_matches = matches[matches['tournament'].str.contains('African', case=False, na=False)]
    afcon_teams = sorted(list(set(afcon_matches['home_team'].unique()) | set(afcon_matches['away_team'].unique())))
    
    # REUSE THE EXACT SAME CALCULATION AS FAVORITES
    team_scores = []
    for team in afcon_teams:
        team_afcon_matches = afcon_matches[
            (afcon_matches['home_team'] == team) | (afcon_matches['away_team'] == team)
        ]
        
        if len(team_afcon_matches) == 0:
            continue
            
        # Calculate AFCON-specific stats (EXACTLY like favorites)
        wins = 0
        goals_scored = 0
        goals_conceded = 0
        
        for _, match in team_afcon_matches.iterrows():
            if match['home_team'] == team:
                goals_scored += match['home_score']
                goals_conceded += match['away_score']
                if match['home_score'] > match['away_score']:
                    wins += 1
            else:
                goals_scored += match['away_score']
                goals_conceded += match['home_score']
                if match['away_score'] > match['home_score']:
                    wins += 1
        
        total = len(team_afcon_matches)
        win_rate = (wins / total) * 100
        avg_goals = goals_scored / total
        
        # Get FIFA ranking (EXACTLY like favorites)
        fifa_score = 50
        if fifa is not None:
            fifa_team = fifa[fifa['country_full'].str.contains(team, case=False, na=False, regex=False)]
            if not fifa_team.empty:
                rank = fifa_team.iloc[0].get('rank', 100)
                fifa_score = max(0, 100 - rank)
        
        # Get market value (EXACTLY like favorites)
        market_score = 0
        if market is not None and 'country' in market.columns:
            if 'player' in market.columns:
                market_agg = market.groupby('country')['market_value'].count()
                player_count = market_agg.get(team, 0)
                market_score = min(player_count / 2, 100)
        
        # Calculate overall score (EXACTLY like favorites)
        overall_score = (
            win_rate * 0.5 +  # 50% AFCON win rate
            fifa_score * 0.30 +  # 30% FIFA ranking
            market_score * 0.10 +  # 10% market value
            (avg_goals * 10) * 0.10  # 10% goal scoring
        )
        
        team_scores.append({
            'team': team,
            'score': round(overall_score, 1),
            'matches': total
        })
    
    team_scores.sort(key=lambda x: x['score'], reverse=True)
    top_16 = team_scores[:16]
    
    # Debug: Print top 5 teams with detailed breakdown
    print("\n=== KNOCKOUT STAGE DEBUG ===")
    for i, t in enumerate(top_16[:5]):
        print(f"{i+1}. {t['team']}: {t['score']} (matches: {t['matches']})")
    print("===========================\n")
    
    # VERIFY: Print Morocco specifically
    morocco = next((t for t in team_scores if 'Morocco' in t['team']), None)
    if morocco:
        print(f"MOROCCO VERIFICATION: {morocco['team']} = {morocco['score']}")
    print("")
    
    # Generate Round of 16 matchups (1 vs 16, 2 vs 15, etc.)
    round_of_16 = []
    for i in range(8):
        match = {
            'match_id': i + 1,
            'team1': top_16[i]['team'],
            'team2': top_16[15 - i]['team'],
            'team1_score': round(top_16[i]['score'], 1),
            'team2_score': round(top_16[15 - i]['score'], 1),
            'winner': top_16[i]['team'] if top_16[i]['score'] > top_16[15 - i]['score'] else top_16[15 - i]['team']
        }
        round_of_16.append(match)
    
    # Generate Quarter-Finals from R16 winners
    quarter_finals = []
    qf_winners = []
    for i in range(4):
        team1 = round_of_16[i * 2]['winner']
        team2 = round_of_16[i * 2 + 1]['winner']
        
        # Find scores for these teams
        team1_data = next((t for t in top_16 if t['team'] == team1), None)
        team2_data = next((t for t in top_16 if t['team'] == team2), None)
        
        winner = team1 if team1_data['score'] > team2_data['score'] else team2
        qf_winners.append(winner)
        
        match = {
            'match_id': i + 1,
            'team1': team1,
            'team2': team2,
            'team1_score': round(team1_data['score'], 1),
            'team2_score': round(team2_data['score'], 1),
            'winner': winner
        }
        quarter_finals.append(match)
    
    # Generate Semi-Finals from QF winners
    semi_finals = []
    sf_winners = []
    for i in range(2):
        team1 = qf_winners[i * 2]
        team2 = qf_winners[i * 2 + 1]
        
        team1_data = next((t for t in top_16 if t['team'] == team1), None)
        team2_data = next((t for t in top_16 if t['team'] == team2), None)
        
        winner = team1 if team1_data['score'] > team2_data['score'] else team2
        sf_winners.append(winner)
        
        match = {
            'match_id': i + 1,
            'team1': team1,
            'team2': team2,
            'team1_score': round(team1_data['score'], 1),
            'team2_score': round(team2_data['score'], 1),
            'winner': winner
        }
        semi_finals.append(match)
    
    # Generate Final from SF winners
    team1_data = next((t for t in top_16 if t['team'] == sf_winners[0]), None)
    team2_data = next((t for t in top_16 if t['team'] == sf_winners[1]), None)
    predicted_champion = sf_winners[0] if team1_data['score'] > team2_data['score'] else sf_winners[1]
    
    final = {
        'team1': sf_winners[0],
        'team2': sf_winners[1],
        'team1_score': round(team1_data['score'], 1),
        'team2_score': round(team2_data['score'], 1),
        'predicted_champion': predicted_champion
    }
    
    return jsonify({
        'round_of_16': round_of_16,
        'quarter_finals': quarter_finals,
        'semi_finals': semi_finals,
        'final': final,
        'debug_top_16': [{'team': t['team'], 'score': round(t['score'], 2)} for t in top_16]  # Debug info
    })

if __name__ == '__main__':
    print("🚀 Starting AFCON 2025 Prediction Dashboard...")
    print("📊 Loading data...")
    
    if load_data():
        print("✅ Data loaded successfully!")
        print("🌐 Server running at http://localhost:5000")
        app.run(debug=True, port=5000)
    else:
        print("❌ Failed to load data. Please check data files exist in 'data/' directory")
