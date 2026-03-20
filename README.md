# Topology Cable Visualizer

**Note: This project was developed with AI assistance.**

Interactive web app for inspecting a 3D point-cloud cable topology layout. It visualizes hang points, cable routing components, and per-point metadata so you can quickly validate lengths, grouping, and routing assumptions.

## Screenshot

![Topology Cable Visualizer Screenshot](Screenshot.jpg)

## What This App Does

- Loads point and cable data from `visualize_points.json`
- Renders a 3D point cloud with orbit/pan/zoom camera controls
- Draws drop lines, ceiling-to-wall runs, and wall-run segments
- Supports multiple color modes (hang depth, horizontal slack, strut, dimmer)
- Shows hover tooltips with cable math and labels per point
- Displays dimensional overlays for drop, c2w, wall run, and total cable

## Controls Overview

- **Color by**: switch color mapping between depth, slack, strut, and dimmer
- **Point size**: adjust rendered point size in the scene
- **Drop line opacity**: set opacity for vertical drop lines
- **Cable-run line opacity**: set opacity for c2w and wall-run line sets
- **Mouse interaction**: drag to orbit, scroll to zoom, right-drag to pan, hover for details

## Data Inputs

- **Primary runtime input**: `visualize_points.json`
- **Source reference data**: `Cable_Lengths_IDs.csv`

If `visualize_points.json` is missing, the app displays an error and suggests generating it via:

`python3 export_visualize_json.py`

## Run Locally

Serve the folder with any static server, then open `index.html` (repo root is also the [GitHub Pages](https://stephanschulz.ca/topology-cable-viz/) entry).

Examples:

- Cursor Live Server
- VS Code Live Server
- Python: `python3 -m http.server`

## Notes

- Built with [Three.js](https://threejs.org/) and addon modules loaded via CDN
- Intended for fast visual QA of cable routing and length breakdowns
