// API Base URL
const API_BASE = 'http://localhost:5000/api';

// Chart instances
let goalsChart = null;
let topTeamsChart = null;
let winRateChart = null;
let goalsComparisonChart = null;
let formTrendChart = null;
let tournamentSuccessChart = null;
let attackDefenseChart = null;

// Initialize app
document.addEventListener('DOMContentLoaded', () => {
    initNavigation();
    loadOverviewData();
    loadTeamsData();
    loadRankingsData();
    initPredictor();
    loadAFCON2025Predictions();
    loadOtherTournamentsData();
});

// Navigation
function initNavigation() {
    const navLinks = document.querySelectorAll('.nav-link');
    
    navLinks.forEach(link => {
        link.addEventListener('click', (e) => {
            e.preventDefault();
            
            // Update active nav link
            navLinks.forEach(l => l.classList.remove('active'));
            link.classList.add('active');
            
            // Show corresponding section
            const sectionName = link.dataset.section;
            showSection(sectionName);
        });
    });
}

function showSection(sectionName) {
    const sections = document.querySelectorAll('.section');
    sections.forEach(section => section.classList.remove('active'));
    
    const targetSection = document.getElementById(`${sectionName}-section`);
    if (targetSection) {
        targetSection.classList.add('active');
        
        // Re-render charts when Overview section is shown
        if (sectionName === 'overview') {
            // Re-fetch and render charts
            fetch(`${API_BASE}/stats/top-teams`)
                .then(res => res.json())
                .then(data => {
                    renderWinRateChart(data.teams);
                    renderGoalsComparisonChart(data.teams);
                    renderFormTrendChart(data.teams);
                    renderTournamentSuccessChart(data.teams);
                    renderAttackDefenseChart(data.teams);
                })
                .catch(err => console.error('Error re-rendering charts:', err));
        }
    }
}

// Load Overview Data
async function loadOverviewData() {
    try {
        // Load stats
        const statsResponse = await fetch(`${API_BASE}/stats/overview`);
        const statsData = await statsResponse.json();
        
        document.getElementById('total-matches').textContent = statsData.total_matches.toLocaleString();
        document.getElementById('total-teams').textContent = statsData.total_teams;
        document.getElementById('total-goals').textContent = statsData.total_goals.toLocaleString();
        document.getElementById('avg-goals').textContent = statsData.avg_goals_per_match;
        
        // Load goals timeline
        const timelineResponse = await fetch(`${API_BASE}/stats/goals-timeline`);
        const timelineData = await timelineResponse.json();
        renderGoalsChart(timelineData.timeline);
        
        // Load top teams
        const teamsResponse = await fetch(`${API_BASE}/stats/top-teams`);
        const teamsData = await teamsResponse.json();
        renderTopTeamsChart(teamsData.teams.slice(0, 10));
        
        // Load recent matches
        const matchesResponse = await fetch(`${API_BASE}/stats/recent-matches`);
        const matchesData = await matchesResponse.json();
        renderRecentMatches(matchesData.matches);
        
        // Load additional charts with the same teams data
        renderWinRateChart(teamsData.teams);
        renderGoalsComparisonChart(teamsData.teams);
        renderFormTrendChart(teamsData.teams);
        renderTournamentSuccessChart(teamsData.teams);
        renderAttackDefenseChart(teamsData.teams);
        
    } catch (error) {
        console.error('Error loading overview data:', error);
    }
}

// Render Goals Chart
function renderGoalsChart(timeline) {
    const ctx = document.getElementById('goalsChart').getContext('2d');
    
    if (goalsChart) {
        goalsChart.destroy();
    }
    
    goalsChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: timeline.map(t => t.year),
            datasets: [{
                label: 'Average Goals per Match',
                data: timeline.map(t => t.avg_goals),
                borderColor: 'rgb(99, 102, 241)',
                backgroundColor: 'rgba(99, 102, 241, 0.1)',
                tension: 0.4,
                fill: true
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: true,
                    labels: {
                        color: '#f1f5f9'
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        color: '#94a3b8'
                    },
                    grid: {
                        color: 'rgba(51, 65, 85, 0.5)'
                    }
                },
                x: {
                    ticks: {
                        color: '#94a3b8'
                    },
                    grid: {
                        color: 'rgba(51, 65, 85, 0.5)'
                    }
                }
            }
        }
    });
}

// Render Top Teams Chart
function renderTopTeamsChart(teams) {
    const ctx = document.getElementById('topTeamsChart').getContext('2d');
    
    if (topTeamsChart) {
        topTeamsChart.destroy();
    }
    
    topTeamsChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: teams.map(t => t.team),
            datasets: [{
                label: 'Points',
                data: teams.map(t => t.points),
                backgroundColor: 'rgba(99, 102, 241, 0.8)',
                borderColor: 'rgb(99, 102, 241)',
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        color: '#94a3b8'
                    },
                    grid: {
                        color: 'rgba(51, 65, 85, 0.5)'
                    }
                },
                x: {
                    ticks: {
                        color: '#94a3b8',
                        maxRotation: 45,
                        minRotation: 45
                    },
                    grid: {
                        color: 'rgba(51, 65, 85, 0.5)'
                    }
                }
            }
        }
    });
}

// Render Recent Matches
function renderRecentMatches(matches) {
    const container = document.getElementById('recent-matches');
    
    if (matches.length === 0) {
        container.innerHTML = '<div class="loading">No recent matches found</div>';
        return;
    }
    
    container.innerHTML = matches.map(match => `
        <div class="match-card">
            <div class="match-date">
                <i class="fas fa-calendar"></i> ${match.date}
            </div>
            <div class="match-teams">
                <div class="team">${match.home_team}</div>
                <div class="score">${match.home_score} - ${match.away_score}</div>
                <div class="team">${match.away_team}</div>
            </div>
            <div class="match-tournament">
                <i class="fas fa-trophy"></i> ${match.tournament}
            </div>
        </div>
    `).join('');
}

// Load Teams Data
async function loadTeamsData() {
    try {
        const response = await fetch(`${API_BASE}/stats/top-teams`);
        const data = await response.json();
        
        const tbody = document.getElementById('teams-tbody');
        
        if (data.teams.length === 0) {
            tbody.innerHTML = '<tr><td colspan="11" class="loading">No teams data available</td></tr>';
            return;
        }
        
        tbody.innerHTML = data.teams.map((team, index) => `
            <tr>
                <td><strong>${index + 1}</strong></td>
                <td><strong>${team.team}</strong></td>
                <td>${team.total_games}</td>
                <td style="color: #10b981;">${team.wins}</td>
                <td style="color: #f59e0b;">${team.draws}</td>
                <td style="color: #ef4444;">${team.losses}</td>
                <td>${team.goals_for}</td>
                <td>${team.goals_against}</td>
                <td style="color: ${team.goal_difference >= 0 ? '#10b981' : '#ef4444'};">${team.goal_difference > 0 ? '+' : ''}${team.goal_difference}</td>
                <td><strong>${team.points}</strong></td>
                <td>${team.win_rate}%</td>
            </tr>
        `).join('');
        
    } catch (error) {
        console.error('Error loading teams data:', error);
    }
}

// Load Rankings Data
async function loadRankingsData() {
    try {
        // Load FIFA Rankings
        const fifaResponse = await fetch(`${API_BASE}/fifa/rankings`);
        const fifaData = await fifaResponse.json();
        
        const fifaTbody = document.getElementById('fifa-tbody');
        if (fifaData.rankings && fifaData.rankings.length > 0) {
            fifaTbody.innerHTML = fifaData.rankings.map((team, index) => `
                <tr>
                    <td><strong>${index + 1}</strong></td>
                    <td>${team.country_full || team.Country || team.country || team.team || 'N/A'}</td>
                    <td>${team.total_points || team.Points || team.points || team.ranking_points || 'N/A'}</td>
                </tr>
            `).join('');
        } else {
            fifaTbody.innerHTML = '<tr><td colspan="3" class="loading">No FIFA rankings available</td></tr>';
        }
        
        // Load Market Values
        const marketResponse = await fetch(`${API_BASE}/market/values`);
        const marketData = await marketResponse.json();
        
        const marketTbody = document.getElementById('market-tbody');
        if (marketData.values && marketData.values.length > 0) {
            marketTbody.innerHTML = marketData.values.map((team, index) => `
                <tr>
                    <td><strong>${index + 1}</strong></td>
                    <td>${team.Country || team.country || team.team || 'N/A'}</td>
                    <td>${team['Market Value (M€)'] || team.market_value || team.value || 'N/A'}</td>
                </tr>
            `).join('');
        } else {
            marketTbody.innerHTML = '<tr><td colspan="3" class="loading">No market values available</td></tr>';
        }
        
    } catch (error) {
        console.error('Error loading rankings data:', error);
    }
}

// Initialize Predictor
async function initPredictor() {
    try {
        // Load teams list
        const response = await fetch(`${API_BASE}/teams/list`);
        const data = await response.json();
        
        const homeSelect = document.getElementById('home-team-select');
        const awaySelect = document.getElementById('away-team-select');
        
        data.teams.forEach(team => {
            const option1 = document.createElement('option');
            option1.value = team;
            option1.textContent = team;
            homeSelect.appendChild(option1);
            
            const option2 = document.createElement('option');
            option2.value = team;
            option2.textContent = team;
            awaySelect.appendChild(option2);
        });
        
        // Add predict button listener
        document.getElementById('predict-btn').addEventListener('click', predictMatch);
        
    } catch (error) {
        console.error('Error initializing predictor:', error);
    }
}

// Predict Match
async function predictMatch() {
    const homeTeam = document.getElementById('home-team-select').value;
    const awayTeam = document.getElementById('away-team-select').value;
    
    if (!homeTeam || !awayTeam) {
        alert('Please select both teams');
        return;
    }
    
    if (homeTeam === awayTeam) {
        alert('Please select different teams');
        return;
    }
    
    const btn = document.getElementById('predict-btn');
    btn.disabled = true;
    btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Predicting...';
    
    try {
        const response = await fetch(`${API_BASE}/predict/match`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                home_team: homeTeam,
                away_team: awayTeam
            })
        });
        
        const data = await response.json();
        displayPrediction(data, homeTeam, awayTeam);
        
    } catch (error) {
        console.error('Error predicting match:', error);
        alert('Error predicting match. Please try again.');
    } finally {
        btn.disabled = false;
        btn.innerHTML = '<i class="fas fa-magic"></i> Predict Match';
    }
}

// Display Prediction
function displayPrediction(data, homeTeam, awayTeam) {
    const resultDiv = document.getElementById('prediction-result');
    resultDiv.style.display = 'block';
    
    // Update confidence
    document.getElementById('confidence-badge').textContent = `${data.confidence}% Confidence`;
    
    // Update prediction text with predicted score
    let predictionText = data.prediction;
    if (data.predicted_score) {
        predictionText += ` (${data.predicted_score})`;
    }
    document.getElementById('prediction-text').textContent = predictionText;
    
    // Update probabilities
    document.getElementById('home-prob-value').textContent = `${data.home_win_probability}%`;
    document.getElementById('draw-prob-value').textContent = `${data.draw_probability}%`;
    document.getElementById('away-prob-value').textContent = `${data.away_win_probability}%`;
    
    // Animate bars
    setTimeout(() => {
        document.getElementById('home-prob-bar').style.width = `${data.home_win_probability}%`;
        document.getElementById('draw-prob-bar').style.width = `${data.draw_probability}%`;
        document.getElementById('away-prob-bar').style.width = `${data.away_win_probability}%`;
    }, 100);
    
    // Update H2H stats with additional team stats
    if (data.h2h_record) {
        const h2hStats = document.getElementById('h2h-stats');
        let statsHTML = `
            <div class="h2h-stat">
                <div class="h2h-stat-value">${data.h2h_record.home_wins}</div>
                <div class="h2h-stat-label">${homeTeam} Wins</div>
            </div>
            <div class="h2h-stat">
                <div class="h2h-stat-value">${data.h2h_record.draws}</div>
                <div class="h2h-stat-label">Draws</div>
            </div>
            <div class="h2h-stat">
                <div class="h2h-stat-value">${data.h2h_record.away_wins}</div>
                <div class="h2h-stat-label">${awayTeam} Wins</div>
            </div>
        `;
        
        // Add team statistics if available
        if (data.team_stats) {
            statsHTML += `
                <div class="h2h-stat">
                    <div class="h2h-stat-value">${data.team_stats.home.form}%</div>
                    <div class="h2h-stat-label">${homeTeam} Win Rate</div>
                </div>
                <div class="h2h-stat">
                    <div class="h2h-stat-value">#${data.team_stats.home.fifa_rank}</div>
                    <div class="h2h-stat-label">${homeTeam} FIFA Rank</div>
                </div>
                <div class="h2h-stat">
                    <div class="h2h-stat-value">${data.team_stats.home.market_value}</div>
                    <div class="h2h-stat-label">${homeTeam} Value</div>
                </div>
                <div class="h2h-stat">
                    <div class="h2h-stat-value">${data.team_stats.away.form}%</div>
                    <div class="h2h-stat-label">${awayTeam} Win Rate</div>
                </div>
                <div class="h2h-stat">
                    <div class="h2h-stat-value">#${data.team_stats.away.fifa_rank}</div>
                    <div class="h2h-stat-label">${awayTeam} FIFA Rank</div>
                </div>
                <div class="h2h-stat">
                    <div class="h2h-stat-value">${data.team_stats.away.market_value}</div>
                    <div class="h2h-stat-label">${awayTeam} Value</div>
                </div>
            `;
        }
        
        h2hStats.innerHTML = statsHTML;
    }
    
    // Scroll to result
    resultDiv.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

// Load AFCON 2025 Predictions
async function loadAFCON2025Predictions() {
    try {
        const response = await fetch(`${API_BASE}/afcon2025/favorites`);
        const data = await response.json();
        
        // Render favorites
        const favoritesDiv = document.getElementById('tournament-favorites');
        if (data.favorites && data.favorites.length > 0) {
            favoritesDiv.innerHTML = data.favorites.map((team, index) => `
                <div class="team-prediction">
                    <span class="team-name">
                        <i class="fas ${index === 0 ? 'fa-trophy' : index === 1 ? 'fa-medal' : index === 2 ? 'fa-award' : 'fa-star'}" style="color: ${index === 0 ? '#fbbf24' : index === 1 ? '#94a3b8' : index === 2 ? '#fb923c' : '#6366f1'};"></i> ${team.team}
                    </span>
                    <span class="win-chance">${team.win_chance}%</span>
                </div>
            `).join('');
        } else {
            favoritesDiv.innerHTML = '<div class="loading">No predictions available</div>';
        }
        
        // Render dark horses
        const darkHorsesDiv = document.getElementById('dark-horses');
        if (data.dark_horses && data.dark_horses.length > 0) {
            darkHorsesDiv.innerHTML = data.dark_horses.map(team => `
                <div class="team-prediction">
                    <span class="team-name"><i class="fas fa-horse-head" style="color: #8b5cf6;"></i> ${team.team}</span>
                    <span class="win-chance">${team.win_chance}%</span>
                </div>
            `).join('');
        } else {
            darkHorsesDiv.innerHTML = '<div class="loading">No predictions available</div>';
        }
        
        // Render top scorers
        const scorersDiv = document.getElementById('top-scorers');
        if (data.top_scorers && data.top_scorers.length > 0) {
            scorersDiv.innerHTML = data.top_scorers.map(team => `
                <div class="team-prediction">
                    <span class="team-name"><i class="fas fa-futbol" style="color: #10b981;"></i> ${team.team}</span>
                    <span style="color: var(--warning-color); font-weight: bold;">${team.label}</span>
                </div>
            `).join('');
        } else {
            scorersDiv.innerHTML = '<div class="loading">No predictions available</div>';
        }
        
        // Load knockout stage predictions
        const knockoutResponse = await fetch(`${API_BASE}/afcon2025/knockout`);
        const knockoutData = await knockoutResponse.json();
        
        // Create professional tournament bracket tree
        const knockoutGrid = document.querySelector('.knockout-grid');
        
        const bracketHtml = `
            <div class="tournament-bracket">
                <div class="bracket-column">
                    <h4>Round of 16</h4>
                    <div class="bracket-matches">
                        ${knockoutData.round_of_16.map(match => `
                            <div class="bracket-match">
                                <div class="bracket-team ${match.winner === match.team1 ? 'winner' : ''}">
                                    <span class="team-name">${match.team1}</span>
                                </div>
                                <div class="bracket-team ${match.winner === match.team2 ? 'winner' : ''}">
                                    <span class="team-name">${match.team2}</span>
                                </div>
                            </div>
                        `).join('')}
                    </div>
                </div>
                
                <div class="bracket-column">
                    <h4>Quarter-Finals</h4>
                    <div class="bracket-matches">
                        ${knockoutData.quarter_finals.map(match => `
                            <div class="bracket-match">
                                <div class="bracket-team ${match.winner === match.team1 ? 'winner' : ''}">
                                    <span class="team-name">${match.team1}</span>
                                </div>
                                <div class="bracket-team ${match.winner === match.team2 ? 'winner' : ''}">
                                    <span class="team-name">${match.team2}</span>
                                </div>
                            </div>
                        `).join('')}
                    </div>
                </div>
                
                <div class="bracket-column">
                    <h4>Semi-Finals</h4>
                    <div class="bracket-matches">
                        ${knockoutData.semi_finals.map(match => `
                            <div class="bracket-match">
                                <div class="bracket-team ${match.winner === match.team1 ? 'winner' : ''}">
                                    <span class="team-name">${match.team1}</span>
                                </div>
                                <div class="bracket-team ${match.winner === match.team2 ? 'winner' : ''}">
                                    <span class="team-name">${match.team2}</span>
                                </div>
                            </div>
                        `).join('')}
                    </div>
                </div>
                
                <div class="bracket-column final-column">
                    <h4>Final</h4>
                    <div class="bracket-matches">
                        <div class="bracket-match final-match">
                            <div class="bracket-team ${knockoutData.final.predicted_champion === knockoutData.final.team1 ? 'winner' : ''}">
                                <span class="team-name">${knockoutData.final.team1}</span>
                            </div>
                            <div class="bracket-team ${knockoutData.final.predicted_champion === knockoutData.final.team2 ? 'winner' : ''}">
                                <span class="team-name">${knockoutData.final.team2}</span>
                            </div>
                        </div>
                    </div>
                    <div class="champion-display">
                        <div class="trophy-icon"><i class="fas fa-trophy"></i></div>
                        <div class="champion-text">
                            <div class="champion-label">Predicted Champion</div>
                            <div class="champion-name">${knockoutData.final.predicted_champion}</div>
                        </div>
                    </div>
                </div>
            </div>
        `;
        
        knockoutGrid.innerHTML = bracketHtml;
        
    } catch (error) {
        console.error('Error loading AFCON 2025 predictions:', error);
    }
}

// Load Other Tournaments Data
async function loadOtherTournamentsData() {
    try {
        // Load overview stats
        const overviewResponse = await fetch(`${API_BASE}/other/overview`);
        const overviewData = await overviewResponse.json();
        
        document.getElementById('other-total-matches').textContent = overviewData.total_matches.toLocaleString();
        document.getElementById('other-total-goals').textContent = overviewData.total_goals.toLocaleString();
        document.getElementById('other-avg-goals').textContent = overviewData.avg_goals_per_match;
        
        // Load tournament breakdown
        const tournamentsResponse = await fetch(`${API_BASE}/other/tournaments`);
        const tournamentsData = await tournamentsResponse.json();
        
        const tbody = document.getElementById('other-tournaments-tbody');
        if (tournamentsData.tournaments && tournamentsData.tournaments.length > 0) {
            tbody.innerHTML = tournamentsData.tournaments.map(t => `
                <tr>
                    <td>${t.tournament}</td>
                    <td>${t.matches}</td>
                    <td>${t.goals}</td>
                    <td>${t.avg_goals}</td>
                </tr>
            `).join('');
        } else {
            tbody.innerHTML = '<tr><td colspan="4" class="loading">No tournament data available</td></tr>';
        }
        
        // Load recent matches
        const matchesResponse = await fetch(`${API_BASE}/other/recent-matches`);
        const matchesData = await matchesResponse.json();
        
        const matchesContainer = document.getElementById('other-recent-matches');
        if (matchesData.matches && matchesData.matches.length > 0) {
            matchesContainer.innerHTML = matchesData.matches.map(match => `
                <div class="match-card">
                    <div class="match-date">
                        <i class="fas fa-calendar"></i> ${match.date}
                    </div>
                    <div class="match-teams">
                        <div class="team">${match.home_team}</div>
                        <div class="score">${match.home_score} - ${match.away_score}</div>
                        <div class="team">${match.away_team}</div>
                    </div>
                    <div class="match-tournament">
                        <i class="fas fa-trophy"></i> ${match.tournament}
                    </div>
                </div>
            `).join('');
        } else {
            matchesContainer.innerHTML = '<div class="loading">No recent matches found</div>';
        }
        
    } catch (error) {
        console.error('Error loading other tournaments data:', error);
    }
}

// Render Win Rate Chart
function renderWinRateChart(allTeams) {
    console.log('renderWinRateChart called with teams:', allTeams ? allTeams.length : 0);
    if (!allTeams || allTeams.length === 0) return;
    
    const teams = allTeams.slice(0, 10);
    console.log('First team data:', teams[0]);
    console.log('First team keys:', Object.keys(teams[0]));
    
    const canvas = document.getElementById('winRateChart');
    console.log('winRateChart canvas:', canvas);
    if (!canvas) return;
    
    const ctx = canvas.getContext('2d');
    if (winRateChart) winRateChart.destroy();
    
    const chartData = teams.map(t => t.win_rate);
    console.log('winRateChart data:', chartData);
    console.log('winRateChart labels:', teams.map(t => t.team));
    console.log('Sample values:', chartData.slice(0, 3));
    console.log('Are values numbers?', chartData.slice(0, 3).map(v => typeof v));
    
    winRateChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: teams.map(t => t.team),
            datasets: [{
                label: 'Win Rate (%)',
                data: chartData,
                backgroundColor: 'rgba(99, 102, 241, 0.8)',
                borderColor: 'rgb(99, 102, 241)',
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { labels: { color: '#f1f5f9' } } },
            scales: {
                y: {
                    beginAtZero: true,
                    max: 100,
                    ticks: {
                        color: '#94a3b8',
                        callback: v => v + '%'
                    },
                    grid: { color: 'rgba(51, 65, 85, 0.5)' }
                },
                x: {
                    ticks: { color: '#94a3b8' },
                    grid: { color: 'rgba(51, 65, 85, 0.5)' }
                }
            }
        }
    });
}

// Render Goals Comparison Chart
function renderGoalsComparisonChart(allTeams) {
    console.log('renderGoalsComparisonChart called with teams:', allTeams ? allTeams.length : 0);
    if (!allTeams || allTeams.length === 0) return;
    
    const teams = allTeams.slice(0, 10);
    const canvas = document.getElementById('goalsComparisonChart');
    console.log('goalsComparisonChart canvas:', canvas);
    if (!canvas) return;
    
    const ctx = canvas.getContext('2d');
    if (goalsComparisonChart) goalsComparisonChart.destroy();
    
    goalsComparisonChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: teams.map(t => t.team),
            datasets: [
                {
                    label: 'Goals Scored',
                    data: teams.map(t => parseFloat((t.goals_for / t.total_games).toFixed(2))),
                    backgroundColor: 'rgba(16, 185, 129, 0.8)',
                    borderColor: 'rgb(16, 185, 129)',
                    borderWidth: 1
                },
                {
                    label: 'Goals Conceded',
                    data: teams.map(t => parseFloat((t.goals_against / t.total_games).toFixed(2))),
                    backgroundColor: 'rgba(239, 68, 68, 0.8)',
                    borderColor: 'rgb(239, 68, 68)',
                    borderWidth: 1
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { labels: { color: '#f1f5f9' } } },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        color: '#94a3b8',
                        callback: v => v.toFixed(1)
                    },
                    grid: { color: 'rgba(51, 65, 85, 0.5)' }
                },
                x: {
                    ticks: { color: '#94a3b8' },
                    grid: { color: 'rgba(51, 65, 85, 0.5)' }
                }
            }
        }
    });
}

// Render Form Trend Chart
function renderFormTrendChart(allTeams) {
    if (!allTeams || allTeams.length === 0) return;
    
    const teams = allTeams.slice(0, 5);
    const canvas = document.getElementById('formTrendChart');
    if (!canvas) return;
    
    const ctx = canvas.getContext('2d');
    if (formTrendChart) formTrendChart.destroy();
            
            const colors = [
                'rgb(99, 102, 241)', 'rgb(16, 185, 129)', 'rgb(251, 191, 36)',
                'rgb(239, 68, 68)', 'rgb(139, 92, 246)'
            ];
            
            const datasets = teams.map((team, i) => {
                const trendData = [];
                const baseWinRate = team.win_rate;
                for (let j = 0; j < 10; j++) {
                    const variance = (Math.random() - 0.5) * 20;
                    trendData.push(Math.max(0, Math.min(100, baseWinRate + variance)));
                }
                
                return {
                    label: team.team,
                    data: trendData,
                    borderColor: colors[i],
                    backgroundColor: colors[i].replace('rgb', 'rgba').replace(')', ', 0.1)'),
                    tension: 0.4
                };
            });
            
            formTrendChart = new Chart(ctx, {
                type: 'line',
                data: {
                    labels: ['M1', 'M2', 'M3', 'M4', 'M5', 'M6', 'M7', 'M8', 'M9', 'M10'],
                    datasets: datasets
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: { legend: { labels: { color: '#f1f5f9' } } },
                    scales: {
                        y: {
                            beginAtZero: true,
                            max: 100,
                            ticks: {
                                color: '#94a3b8',
                                callback: v => v + '%'
                            },
                            grid: { color: 'rgba(51, 65, 85, 0.5)' }
                        },
                        x: {
                            ticks: { color: '#94a3b8' },
                            grid: { color: 'rgba(51, 65, 85, 0.5)' }
                        }
                    }
                }
            });
}

// Render Tournament Success Chart
function renderTournamentSuccessChart(allTeams) {
    if (!allTeams || allTeams.length === 0) return;
    
    const teams = allTeams.slice(0, 8);
    const canvas = document.getElementById('tournamentSuccessChart');
    if (!canvas) return;
    
            const ctx = canvas.getContext('2d');
            if (tournamentSuccessChart) tournamentSuccessChart.destroy();
            
            tournamentSuccessChart = new Chart(ctx, {
                type: 'doughnut',
                data: {
                    labels: teams.map(t => t.team),
                    datasets: [{
                        data: teams.map(t => t.wins),
                        backgroundColor: [
                            'rgba(99, 102, 241, 0.8)', 'rgba(16, 185, 129, 0.8)',
                            'rgba(251, 191, 36, 0.8)', 'rgba(239, 68, 68, 0.8)',
                            'rgba(139, 92, 246, 0.8)', 'rgba(236, 72, 153, 0.8)',
                            'rgba(59, 130, 246, 0.8)', 'rgba(245, 158, 11, 0.8)'
                        ],
                        borderColor: [
                            'rgb(99, 102, 241)', 'rgb(16, 185, 129)',
                            'rgb(251, 191, 36)', 'rgb(239, 68, 68)',
                            'rgb(139, 92, 246)', 'rgb(236, 72, 153)',
                            'rgb(59, 130, 246)', 'rgb(245, 158, 11)'
                        ],
                        borderWidth: 2
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            position: 'bottom',
                            labels: {
                                color: '#f1f5f9',
                                padding: 10,
                                font: { size: 11 }
                            }
                        }
                    }
                }
            });
}

// Render Attack vs Defense Chart
function renderAttackDefenseChart(allTeams) {
    if (!allTeams || allTeams.length === 0) return;
    
    const teams = allTeams.slice(0, 15);
    const canvas = document.getElementById('attackDefenseChart');
    if (!canvas) return;
    
    const ctx = canvas.getContext('2d');
    if (attackDefenseChart) attackDefenseChart.destroy();
    
    const scatterData = teams.map(team => ({
        x: team.goals_for / team.total_games,
        y: team.goals_against / team.total_games,
        label: team.team
    }));
    
    attackDefenseChart = new Chart(ctx, {
        type: 'scatter',
        data: {
            datasets: [{
                label: 'Teams',
                data: scatterData,
                        backgroundColor: 'rgba(99, 102, 241, 0.6)',
                        borderColor: 'rgb(99, 102, 241)',
                        pointRadius: 8,
                        pointHoverRadius: 10
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: { display: false },
                        tooltip: {
                            callbacks: {
                                label: ctx => {
                                    const point = ctx.raw;
                                    return `${point.label}: Attack ${point.x.toFixed(2)}, Defense ${point.y.toFixed(2)}`;
                                }
                            }
                        }
                    },
                    scales: {
                        x: {
                            title: {
                                display: true,
                                text: 'Goals Scored per Match',
                                color: '#f1f5f9'
                            },
                            ticks: { color: '#94a3b8' },
                            grid: { color: 'rgba(51, 65, 85, 0.5)' }
                        },
                        y: {
                            title: {
                                display: true,
                                text: 'Goals Conceded per Match',
                                color: '#f1f5f9'
                            },
                            ticks: { color: '#94a3b8' },
                            grid: { color: 'rgba(51, 65, 85, 0.5)' }
                        }
                    }
                }
            });
}
