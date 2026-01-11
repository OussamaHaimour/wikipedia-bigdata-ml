# Dashboard Grafana Avancé : Analyse des Sujets et Sous-types

Ce guide propose des requêtes optimisées pour exploiter la nouvelle structure de données (`topic` et `subtype`).

## 1. Vue d'Ensemble des Catégories (Topics)

### Distribution Globale (Pie Chart)
Analyse la répartition des grands domaines d'activité.
```sql
SELECT count("count") 
FROM "edits" 
WHERE $timeFilter 
GROUP BY "topic"
```

### Évolution Temporelle des Topics (Time Series)
Permet de voir quel sujet domine l'actualité en temps réel.
```sql
SELECT count("count") 
FROM "edits" 
WHERE $timeFilter 
GROUP BY time(2m), "topic" fill(0)
```

---

## 2. Analyse Approfondie du Sport (Subtypes)

### Répartition par Sport (Bar Chart)
Compare la popularité des différents sports classifiés.
```sql
SELECT count("count") 
FROM "edits" 
WHERE "topic" = 'sport' AND "subtype" != 'unknown' AND $timeFilter 
GROUP BY "subtype"
```

### Sport vs Football (Time Series)
Compare le football (très dominant) par rapport aux autres sports.
```sql
SELECT count("count") 
FROM "edits" 
WHERE "topic" = 'sport' AND $timeFilter 
GROUP BY time(5m), "subtype" fill(0)
```

---

## 3. Analyse de la Technologie (Subtypes)

### Intelligence Artificielle vs Logiciels
Suit l'activité autour des nouveaux mots-clés IA.
```sql
SELECT count("count") 
FROM "edits" 
WHERE "topic" = 'tech' AND $timeFilter 
GROUP BY "subtype"
```

---

## 4. Métriques de Qualité et Automatisation

### Humains vs Bots par Catégorie (Stacked Bar Chart)
Déterminez quels domaines sont les plus "automatisés".
```sql
SELECT count("count") 
FROM "edits" 
WHERE $timeFilter 
GROUP BY "topic", "bot"
```
i
### Activité par Langue/Wik (Table)
```sql
SELECT count("count") 
FROM "edits" 
WHERE $timeFilter 
GROUP BY "wiki"
```

---

## 5. Configuration Recommandée
- **Refresh rate**: 5s ou 10s.
- **Time range**: "Last 15 minutes" ou "Last 1 hour".
- **Variables**: Vous pouvez ajouter une variable `$Topic` dans Grafana pour filtrer dynamiquement tous les graphiques.
  - Query: `SHOW TAG VALUES FROM "edits" WITH KEY = "topic"`
