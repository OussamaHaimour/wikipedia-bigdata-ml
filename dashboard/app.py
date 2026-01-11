import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import plotly.express as px
import plotly.graph_objects as go
from utils import (
    list_saved_models,
    estimate_edits_for_duration,
    get_hdfs_analytics,
    run_spark_training,
    run_spark_inference,
    get_topic_stats
)

# Page Configuration
st.set_page_config(
    page_title="Wikipedia ML Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .algo-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 15px;
        color: white;
        margin: 0.5rem 0;
    }
    .success-box {
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        border-radius: 5px;
        padding: 1rem;
        color: #155724;
    }
    .stButton>button {
        width: 100%;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        padding: 0.75rem;
        font-size: 1.1rem;
        border-radius: 10px;
    }
    .algorithm-box {
        border: 2px solid #667eea;
        border-radius: 10px;
        padding: 1rem;
        margin: 0.5rem 0;
    }
</style>
""", unsafe_allow_html=True)

# =====================
# ALGORITHM DEFINITIONS
# =====================
ALGORITHMS = {
    "RandomForest": {
        "name": "Random Forest Classifier",
        "icon": "🌲",
        "description": "Modèle robuste utilisant le titre, le commentaire, l'origine (wiki) et le bot-status.",
        "best_for": "Classification multi-critères, sans keywords",
        "data_prep": "TF-IDF (Title + Comment) + Metadata (Bot, Lang)",
        "min_data": "1000 éditions",
        "training_time": "Rapide (< 5 min)"
    },
    "TrendingPredictor": {
        "name": "Trending LSTM Predictor",
        "icon": "📈",
        "description": "Réseau de neurones récurrent (LSTM) pour prédire les pics d'activité futurs.",
        "best_for": "Prédiction des tendances, séries temporelles",
        "data_prep": "Time-series aggregation (Hourly buckets)",
        "min_data": "48 heures de données",
        "training_time": "Lent (10-20 min)"
    }
}

# Sidebar Navigation
st.sidebar.title("🧭 Navigation")
page = st.sidebar.radio(
    "Naviguer vers:",
    ["🏠 Home", "🎓 Training", "🔮 Prediction", "📦 Models", "📊 Batch Analytics"]
)

# =====================
# HOME PAGE
# =====================
if page == "🏠 Home":
    st.markdown('<h1 class="main-header">📊 Wikipedia ML Dashboard</h1>', unsafe_allow_html=True)
    
    # Analysis Mode Selector
    st.subheader("⚙️ Configuration de l'Analyse")
    analysis_mode = st.radio(
        "Mode d'analyse HDFS:",
        ["Rapide (Aperçu)", "Complet (Toutes les données)"],
        horizontal=True,
        help="Le mode Rapide utilise un échantillon. Le mode Complet analyse les 90,000+ ملفات."
    )
    
    # Metrics Row (from HDFS)
    col1, col2, col3, col4 = st.columns(4)
    
    models = list_saved_models()
    
    # Refresh button
    if st.button("🔄 Actualiser les données"):
        st.rerun()

    mode_val = "quick" if "Rapide" in analysis_mode else "full"
    hdfs_data = get_hdfs_analytics(mode=mode_val)
    
    # Calculate metrics from HDFS
    if hdfs_data and not isinstance(hdfs_data.get('error'), str):
        # Handle cases where full mode might have different schema
        total_edits = hdfs_data.get('total_records', 0)
        topic_count = len(hdfs_data['topics']) if 'topics' in hdfs_data else 0
        topic_stats = hdfs_data['topics'].to_dict('records') if 'topics' in hdfs_data else []
    else:
        total_edits = 0
        topic_count = 0
        topic_stats = []
        if hdfs_data and 'message' in hdfs_data:
            st.warning(hdfs_data['message'])
    
    with col1:
        st.metric("📝 Total Edits (HDFS)", f"{int(total_edits):,}")
    with col2:
        st.metric("📑 Topics", topic_count)
    with col3:
        st.metric("🤖 Saved Models", len(models))
    with col4:
        st.metric("⏱️ Status", "🟢 Running")
    
    st.divider()
    
    # Available Algorithms
    st.subheader("🧠 Algorithmes Disponibles")
    
    cols = st.columns(2)
    for i, (algo_key, algo) in enumerate(ALGORITHMS.items()):
        with cols[i % 2]:
            st.markdown(f"""
            <div class="algorithm-box">
                <h3>{algo['icon']} {algo['name']}</h3>
                <p>{algo['description']}</p>
                <small>⏱️ {algo['training_time']}</small>
            </div>
            """, unsafe_allow_html=True)
    
    st.divider()
    
    # Topic Distribution Chart (from HDFS)
    if topic_stats:
        st.subheader("📊 Distribution des Topics (HDFS)")
        df = pd.DataFrame(topic_stats[:15])
        fig = px.bar(
            df, x='topic', y='count',
            title='Top 15 Topics par nombre d\'éditions',
            color='count',
            color_continuous_scale='viridis'
        )
        fig.update_layout(xaxis_tickangle=-45)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("📭 Aucune donnée HDFS. Attendez que Spark Streaming remplisse les données.")

# =====================
# TRAINING PAGE
# =====================
elif page == "🎓 Training":
    st.markdown('<h1 class="main-header">🎓 Entraînement du Modèle</h1>', unsafe_allow_html=True)
    
    # Step 1: Algorithm Selection
    st.subheader("1️⃣ Choisir l'Algorithme")
    
    algo_choice = st.selectbox(
        "Sélectionnez l'algorithme d'apprentissage:",
        options=list(ALGORITHMS.keys()),
        format_func=lambda x: f"{ALGORITHMS[x]['icon']} {ALGORITHMS[x]['name']}"
    )
    
    # Show algorithm details
    algo = ALGORITHMS[algo_choice]
    col1, col2 = st.columns(2)
    with col1:
        st.info(f"""
        **{algo['icon']} {algo['name']}**
        
        📝 {algo['description']}
        
        ✅ **Idéal pour:** {algo['best_for']}
        """)
    with col2:
        st.warning(f"""
        **Configuration:**
        
        📊 **Préparation données:** {algo['data_prep']}
        
        📏 **Données min:** {algo['min_data']}
        
        ⏱️ **Temps:** {algo['training_time']}
        """)
    
    st.divider()
    
    # Use any available HDFS data if already loaded, else trigger a quick scan
    hdfs_data = get_hdfs_analytics(mode="quick")
    total_edits = hdfs_data.get('total_records', 0) if hdfs_data and not isinstance(hdfs_data.get('error'), str) else 0

    # Step 2: Data Strategy (Auto)
    st.subheader("2️⃣ Stratégie de Données (Automatique)")
    st.info("💡 Le système a automatiquement sélectionné la meilleure stratégie : **Analyse Complète + Gestion Temporelle Intelligente**.")
    data_info = "auto_optimized"

    st.divider()
    
    # Step 3: Model Name
    st.subheader("3️⃣ Nom du Modèle")
    model_name = st.text_input(
        "Nom du modèle",
        value=f"{algo_choice}_{data_info}_{datetime.now().strftime('%H%M')}",
        help="Donnez un nom unique à votre modèle"
    )
    
    st.divider()
    
    # Training Button
    from utils import run_spark_training
    
    if st.button("🚀 Démarrer l'Entraînement", type="primary"):
        with st.spinner(f"🔄 Exécution du Job Spark ({algo['name']})..."):
            status_placeholder = st.empty()
            status_placeholder.info(f"⏳ Soumission du job Spark pour {algo_choice}... cela peut prendre quelques minutes.")
            
            # Execute real Spark Job
            result = run_spark_training(
                algo=algo_choice,
                model_name=model_name,
                data_mode=data_info
            )
            
            if result.get("success"):
                st.success(f"✅ **Entraînement Terminé avec succès!**")
                st.balloons()
                
                # Extract metrics from output
                output = result.get("stdout", "")
                accuracy = None
                if "Model Accuracy:" in output:
                    try:
                        acc_line = [l for l in output.split('\n') if 'Model Accuracy:' in l][0]
                        accuracy = float(acc_line.split(':')[1].strip().replace('%', ''))
                    except: pass
                
                st.subheader("📈 Métriques du Modèle")
                col1, col2, col3 = st.columns(3)
                
                if algo_choice != "TrendingPredictor":
                    with col1: 
                        if accuracy:
                            st.metric("🎯 Précision", f"{accuracy:.2f}%")
                        else:
                            st.metric("🎯 Status", "Success")
                    with col2: st.metric("📂 Modèle", model_name[:15] + "...")
                    with col3: st.metric("🔗 Cluster", "Spark-Master")
                else:
                    with col1: st.metric("📈 Modèle", "LSTM")
                    with col2: st.metric("🧠 Framework", "Keras/TF")
                    with col3: st.metric("📉 Loss", "MSE")

                with st.expander("📄 Voir les Logs Complets"):
                    st.code(output)
                
                st.markdown(f"""
                **Détails:**
                - **Algorithme:** {algo['icon']} {algo['name']}
                - **Sauvegardé:** `/models/wikipedia/{model_name}`
                - **Source:** Toutes les données HDFS
                """)
            else:
                st.error("❌ **Échec de l'entraînement**")
                st.error(result.get("error", "Erreur inconnue"))

                with st.expander("⚠️ Voir l'Erreur (Stderr)"):
                    st.code(result.get("stderr"))

# =====================
# PREDICTION PAGE
# =====================
elif page == "🔮 Prediction":
    st.markdown('<h1 class="main-header">🔮 Prédiction des Topics</h1>', unsafe_allow_html=True)
    
    # Step 1: Model Selection
    st.subheader("1️⃣ Sélectionner le Modèle")
    models = list_saved_models()
    
    # Mock models for demo
    if not models:
        models = [
            {"name": "RandomForest_demo_20241207", "date": datetime.now(), "algo": "RandomForest"},
            {"name": "NaiveBayes_demo_20241207", "date": datetime.now(), "algo": "NaiveBayes"}
        ]
    
    model_options = [m['name'] for m in models]
    selected_model = st.selectbox("Choisir un modèle entraîné:", model_options)
    
    # Detect algorithm from model name
    detected_algo = "RandomForest"
    if "lstm" in selected_model.lower() or "trending" in selected_model.lower():
        detected_algo = "TrendingPredictor"
    
    algo = ALGORITHMS[detected_algo]
    st.info(f"🧠 Algorithme détecté: **{algo['icon']} {algo['name']}**")
    
    st.divider()
    
    # Prediction Button - Direct without time range selection
    if st.button("🔮 Générer la Prédiction", type="primary"):
        from utils import run_lstm_prediction, run_spark_inference

        if detected_algo == "TrendingPredictor":
            # LSTM PREDICTION - Show chart and values
            with st.spinner("🧠 Calcul des prévisions LSTM..."):
                forecast_res = run_lstm_prediction(model_name=selected_model, horizon_hours=24)
                
                if "success" in forecast_res:
                    st.success(f"📈 Prévision LSTM générée pour les prochaines 24 heures!")
                    
                    # Historical + Forecast Values
                    st.subheader("📊 Valeurs Historiques (12 dernières heures)")
                    hist_df = pd.DataFrame({
                        'Heure': [f"-{i}h" for i in range(len(forecast_res['historical']), 0, -1)],
                        'Éditions': forecast_res['historical']
                    })
                    st.dataframe(hist_df, use_container_width=True)
                    
                    st.subheader("🔮 Prévisions (24 prochaines heures)")
                    forecast_df = pd.DataFrame(forecast_res['forecast'])
                    st.dataframe(forecast_df, use_container_width=True)
                    
                    # Chart - Evolution
                    st.subheader("📈 Évolution - Historique et Prévision")
                    fig = go.Figure()
                    
                    # Historical line
                    hist_x = [f"-{i}h" for i in range(len(forecast_res['historical']), 0, -1)]
                    fig.add_trace(go.Scatter(
                        x=hist_x, 
                        y=forecast_res['historical'], 
                        name="Historique", 
                        line=dict(color='#3b82f6', width=3),
                        mode='lines+markers'
                    ))
                    
                    # Forecast line
                    fig.add_trace(go.Scatter(
                        x=forecast_df['time'], 
                        y=forecast_df['predicted_count'], 
                        name="Prévision LSTM", 
                        line=dict(color='#ef4444', width=3, dash='dash'),
                        mode='lines+markers'
                    ))
                    
                    fig.update_layout(
                        title="Tendance des Éditions Wikipedia",
                        xaxis_title="Temps",
                        yaxis_title="Nombre d'Éditions",
                        hovermode='x unified'
                    )
                    st.plotly_chart(fig, use_container_width=True)
                    
                    col1, col2 = st.columns(2)
                    with col1: st.metric("📈 Pic Prédit", f"{int(forecast_df['predicted_count'].max()):,}")
                    with col2: st.metric("📉 Minimum Prédit", f"{int(forecast_df['predicted_count'].min()):,}")
                else:
                    st.error(f"❌ Erreur: {forecast_res.get('error', 'Impossible de générer la prévision')}")
        
        else:
            # RANDOM FOREST CLASSIFICATION - Show table
            with st.spinner(f"🌲 Classification avec {selected_model}..."):
                inference_res = run_spark_inference(selected_model, hours=24)
                
            if "success" in inference_res:
                st.success(f"✅ Classification terminée!")
                data = inference_res['data']
                
                # 1. Top Topics Stats
                stats = data.get('stats', [])
                st.subheader(f"🏆 Top Topics Classifiés")
                
                df_stats = pd.DataFrame(stats)
                st.dataframe(df_stats[['rank', 'topic', 'count']], use_container_width=True)
                
                # 2. Visualization
                fig = px.bar(
                    df_stats, 
                    x='topic', 
                    y='count', 
                    color='topic',
                    title="Distribution des Topics Classifiés",
                    text_auto=True
                )
                fig.update_layout(showlegend=False)
                st.plotly_chart(fig, use_container_width=True)
                
                # 3. Sample Classifications Table
                st.subheader("📋 Exemples de Classifications")
                samples = data.get('samples', [])
                if samples:
                    df_samples = pd.DataFrame(samples)
                    # Use predicted_topic column if available, else topic
                    topic_col = 'predicted_topic' if 'predicted_topic' in df_samples.columns else 'topic'
                    st.dataframe(df_samples, use_container_width=True)

            else:
                st.error(f"❌ Erreur: {inference_res.get('details', 'Échec de la classification')}")

# =====================
# MODELS PAGE
# =====================
elif page == "📦 Models":
    st.markdown('<h1 class="main-header">📦 Modèles Sauvegardés</h1>', unsafe_allow_html=True)
    
    models = list_saved_models()
    
    # Demo models if none exist
    if not models:
        st.info("📭 Aucun modèle sauvegardé. Allez à Training pour créer un modèle.")
        st.divider()
        st.subheader("📋 Modèles de démonstration disponibles:")
        demo_models = [
            ("RandomForest", "🌲", "Classification multi-classe"),
            ("NaiveBayes", "📊", "Classification probabiliste"),
            ("GradientBoosting", "🚀", "Ensemble boosting"),
            ("LogisticRegression", "📈", "Régression logistique"),
            ("TimeSeries_ARIMA", "📉", "Séries temporelles")
        ]
        for name, icon, desc in demo_models:
            st.markdown(f"- {icon} **{name}**: {desc}")
    else:
        st.subheader(f"📋 {len(models)} Modèle(s) Disponible(s)")
        
        for model in models:
            with st.expander(f"🤖 {model['name']}", expanded=False):
                col1, col2 = st.columns(2)
                with col1:
                    st.write(f"📅 Créé: {model['date'].strftime('%Y-%m-%d %H:%M')}")
                with col2:
                    st.write(f"📁 Path: `/models/wikipedia/{model['name']}`")
    
    st.divider()
    
    # Algorithm comparison
    st.subheader("📊 Comparaison des Algorithmes")
    
    comparison_data = []
    for key, algo in ALGORITHMS.items():
        comparison_data.append({
            "Algorithme": f"{algo['icon']} {algo['name']}",
            "Temps": algo['training_time'],
            "Données Min": algo['min_data'],
            "Idéal Pour": algo['best_for']
        })
    
    df = pd.DataFrame(comparison_data)
    st.table(df)

# =====================
# BATCH ANALYTICS PAGE
# =====================
elif page == "📊 Batch Analytics":
    st.markdown('<h1 class="main-header">📊 Analyse Batch (HDFS)</h1>', unsafe_allow_html=True)
    
    # Analysis Mode Selector
    st.subheader("⚙️ Configuration de l'Analyse")
    analysis_mode = st.radio(
        "Mode d'analyse HDFS (Batch):",
        ["Rapide (Aperçu)", "Complet (Toutes les données)"],
        horizontal=True,
        key="batch_analysis_mode_selector"
    )
    
    # Refresh Button
    if st.button("🔄 Rafraîchir les données HDFS"):
        st.cache_data.clear()
        st.cache_resource.clear()
    
    mode_val = "quick" if "Rapide" in analysis_mode else "full"
    analytics_data = get_hdfs_analytics(mode=mode_val)
    
    # Check for specific error responses from utils.py
    if isinstance(analytics_data, dict) and 'error' in analytics_data:
        if analytics_data['error'] == 'no_data':
            st.warning("⏳ " + analytics_data.get('message', 'Aucune donnée dans HDFS.'))
            st.info("💡 **Solution:** Attendez 2-3 minutes que Spark Streaming collecte des données.")
        elif analytics_data['error'] == 'no_path':
            st.warning("📂 " + analytics_data.get('message', 'Chemin HDFS introuvable.'))
            st.info("💡 **Solution:** التحقق من تشغيل خدمة spark-streaming.")
        else:
            st.error(f"❌ Erreur: {analytics_data.get('error', 'Inconnue')}")
        analytics_data = None # Stop processing if error

    if analytics_data:
        # 1. Global Metrics
        st.subheader("1️⃣ Vue d'Ensemble")
        total_vol = analytics_data['volume']['count'].sum() if not analytics_data['volume'].empty else 0
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("📦 Volume Total (HDFS)", f"{total_vol:,}")
        with col2:
            st.metric("📅 Période", "Tout l'historique")
        
        st.divider()
        
        # 2. Topic Analysis
        st.subheader("2️⃣ Analyse des Sujets")
        
        tab1, tab2 = st.tabs(["Distribution", "Évolution Temporelle"])
        
        with tab1:
            col1, col2 = st.columns(2)
            with col1:
                # Pie Chart
                fig_pie = px.pie(
                    analytics_data['topics'], 
                    values='count', 
                    names='topic', 
                    title='Distribution des Topics',
                    hole=0.4
                )
                st.plotly_chart(fig_pie, use_container_width=True)
            
            with col2:
                # Bar Chart
                fig_bar = px.bar(
                    analytics_data['topics'], 
                    x='topic', 
                    y='count',
                    color='count',
                    title='Éditions par Topic',
                    text_auto='.2s'
                )
                st.plotly_chart(fig_bar, use_container_width=True)
        
        with tab2:
            # Time Series
            if 'topic_evolution' in analytics_data and not analytics_data['topic_evolution'].empty:
                fig_line = px.line(
                    analytics_data['topic_evolution'], 
                    x='time', 
                    y='count', 
                    color='topic', 
                    title='Évolution des Topics par Heure',
                    markers=True
                )
                st.plotly_chart(fig_line, use_container_width=True)
            else:
                st.info("Données temporelles insuffisantes (Analyse complète requise pour l'évolution).")

        st.divider()

        # 3. Subtype Deep Dive
        st.subheader("3️⃣ Analyse Détaillée (Subtypes)")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 🏅 Sport Analysis")
            if not analytics_data['sport_subtypes'].empty:
                # Categorical Histogram (as requested)
                fig_sport = px.bar(
                    analytics_data['sport_subtypes'], 
                    x='subtype', 
                    y='count',
                    color='subtype',
                    title='Distribution par Sport (Histogramme)',
                    text='count'
                )
                fig_sport.update_traces(textposition='outside')
                st.plotly_chart(fig_sport, use_container_width=True)
            elif not analytics_data['sport_evolution'].empty:
                # Fallback to time series if no subtype agg
                fig_sport = px.bar(
                    analytics_data['sport_evolution'], 
                    x='time', 
                    y='count',
                    color='subtype',
                    title='Évolution des Sports (Time)',
                    barmode='group'
                )
                st.plotly_chart(fig_sport, use_container_width=True)
            else:
                st.info("Pas de données sportives.")
                
        with col2:
            st.markdown("### 💻 Tech Analysis")
            if not analytics_data['tech_subtypes'].empty:
                fig_tech = px.bar(
                    analytics_data['tech_subtypes'], 
                    x='subtype', 
                    y='count',
                    color='subtype',
                    title='Tech Trends (AI vs Software vs Hardware)'
                )
                st.plotly_chart(fig_tech, use_container_width=True)
            else:
                st.info("Pas de données technologiques.")

        st.divider()

        # 4. Bot & Language Analysis
        st.subheader("4️⃣ Qualité & Origine")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 🤖 Humains vs Bots")
            if not analytics_data['bot_stats'].empty:
                # Stacked Bar Chart for Bot vs Human
                fig_bot = px.bar(
                    analytics_data['bot_stats'], 
                    x='topic', 
                    y='count', 
                    color='bot', 
                    barmode='stack',  # Stacked as requested
                    title='Répartition Bot/Humain par Topic',
                    labels={'bot': 'Is Bot?'}
                )
                st.plotly_chart(fig_bot, use_container_width=True)
        
        with col2:
            st.markdown("### 🌍 Top Wikis")
            if not analytics_data['languages'].empty:
                st.dataframe(
                    analytics_data['languages'].rename(columns={'server_name': 'Wiki', 'count': 'Éditions'}),
                    use_container_width=True,
                    hide_index=True
                )
        
        st.divider()
        
        # 5. Model Documentation (Explainability)
        st.subheader("5️⃣ Documentation des Modèles")
        with st.expander("📖 Comprendre les Modèles Utilisés", expanded=True):
            st.markdown("""
            ### 🌲 RandomForest Classifier (Classification de Topics)
            *   **Objectif :** Déterminer automatiquement le sujet d'une modification (ex: Sport, Tech, Politique) sans se baser uniquement sur des mots-clés.
            *   **Entrées :** Titre de la page, Commentaire de l'utilisateur, Taille de la modification, Statut Bot, Wiki source.
            *   **Fonctionnement :** Utilise un ensemble d'arbres de décision (32 arbres) pour voter sur la catégorie la plus probable. Il apprend des modèles complexes (ex: les bots modifient souvent 'wikidata' avec de petites tailles).
            *   **Usage :** Alimente les camemberts de distribution et filtres en temps réel.

            ### 🧠 LSTM Trending Predictor (Prédiction de Tendances)
            *   **Objectif :** Anticiper le volume futur des modifications pour détecter les pics de charge ou les tendances virales.
            *   **Entrées :** Historique des volumes d'édition des dernières 12 heures (Série Temporelle).
            *   **Fonctionnement :** Réseau de neurones récurrents (Long Short-Term Memory) capable de retenir des dépendances à long terme dans les séquences temporelles.
            *   **Usage :** Génère la courbe de prévision dans l'onglet "Prediction" (Ligne rouge pointillée).
            """)

# Footer
st.sidebar.divider()
st.sidebar.caption("Wikipedia ML Dashboard v2.0")
st.sidebar.caption("Multi-Algorithm Support")
st.sidebar.caption("© 2024 Big Data Project")
