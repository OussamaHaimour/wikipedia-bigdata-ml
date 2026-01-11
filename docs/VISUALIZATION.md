# Guide de Visualisation (Grafana + InfluxDB)

Pour visualiser les données en temps réel (Speed Layer), nous utilisons **Grafana** connecté à **InfluxDB**.

## 1. Accéder à Grafana
- **URL**: [http://localhost:3000](http://localhost:3000)
- **Login**: `admin`
- **Password**: `admin` (Il vous demandera de changer, vous pouvez "Skip")

## 2. Connecter la Source de Données (InfluxDB)
1. Allez dans **Configuration** (icône engrenage) -> **Data Sources**.
2. Cliquez sur **Add data source**.
3. Choisissez **InfluxDB**.
4. Configurez comme suit :
   - **Name**: `WikipediaStream`
   - **URL**: `http://influxdb:8086`
   - **Database**: `wikipedia_metrics`
5. Cliquez sur **Save & Test**. Vous devriez voir "Data source is working".

## 3. Créer le Dashboard "Tendances Wikipedia"
1. Cliquez sur **Create** (icône +) -> **Dashboard**.
2. Cliquez sur **Add a new panel**.

### Graphique 1 : Éditions par Topic (Bar Chart)
Ce graphique montre le nombre d'éditions par catégorie (Sport, Politics, etc.) en temps réel.

- **Data Source**: `WikipediaStream`
- **Query** (Mode éditeur ou constructeur) :
  ```sql
  SELECT count("count") FROM "edits" WHERE $timeFilter GROUP BY time(30s), "topic" fill(0)
  ```
- **Alias by**: `[[tag_topic]]`
- **Visualization**: Choisissez "Time series" ou "Bar chart".

### Graphique 2 : Volume Total (Stat)
- **Query** :
  ```sql
  SELECT count("count") FROM "edits" WHERE $timeFilter
  ```
- **Visualization**: "Stat"

### Graphique 3 : Bot vs Humain (Pie Chart)
- **Query** :
  ```sql
  SELECT count("count") FROM "edits" WHERE $timeFilter GROUP BY "bot"
  ```
- **Visualization**: "Pie Chart" (si installé) ou "Bar Gauge".

## 4. Sauvegarder
- Cliquez sur l'icône de disquette en haut à droite.
- Nommez votre dashboard "Wikipedia Real-time".

---

## 💡 Astuce
Pour voir des données, assurez-vous que le script de streaming tourne :
```bash
docker logs -f speed-layer
```
Vous devriez voir des messages être traités.
