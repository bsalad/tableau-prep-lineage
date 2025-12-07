"""
Interactive Tableau Lineage Dashboard with Dropdown Filter

Flow: Database → Table → Column → Datasource → Workbook → Dashboard → Sheet → Field
Filter by Dashboard using dropdown menu
"""

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import argparse
from pathlib import Path
from collections import defaultdict


def load_field_lineage(csv_path: str) -> pd.DataFrame:
    """Load the field lineage CSV."""
    df = pd.read_csv(csv_path)
    df = df.fillna('N/A')
    return df


def get_dashboard_list(df: pd.DataFrame) -> list:
    """Get unique list of dashboards."""
    dashboards = set()
    for dashboards_str in df['dashboards'].unique():
        if dashboards_str != 'N/A':
            for dashboard in str(dashboards_str).split(', '):
                dashboards.add(dashboard)
    return sorted(list(dashboards))


def create_sankey_for_dashboard(df: pd.DataFrame, dashboard_name: str, workbook_name: str = "230901 Partner Dashboards") -> dict:
    """
    Create Sankey diagram data for a specific dashboard.
    Flow: Database → Table → Column → Datasource → Workbook → Dashboard → Sheet → Field
    """
    
    # Filter for specific dashboard
    if dashboard_name != "All Dashboards":
        df_filtered = df[df['dashboards'].str.contains(dashboard_name, case=False, na=False)]
    else:
        df_filtered = df.copy()
    
    if df_filtered.empty:
        return None
    
    nodes = []
    node_dict = {}
    links = []
    
    def get_or_create_node(name: str, layer: str) -> int:
        """Get node index, creating if doesn't exist."""
        full_name = f"{layer}|{name}"
        if full_name not in node_dict:
            node_dict[full_name] = len(nodes)
            nodes.append({'name': name, 'layer': layer})
        return node_dict[full_name]
    
    # Track flows
    flow_counts = defaultdict(int)
    
    for _, row in df_filtered.iterrows():
        if row['database_name'] == 'N/A' or row['table_name'] == 'N/A':
            continue
        
        # Build the lineage chain
        db = row['database_name']
        table = f"{row['schema']}.{row['table_name']}" if row['schema'] != 'N/A' else row['table_name']
        column = row['column_name']
        datasource = row['datasource_name']
        sheet = row['sheet_name']
        field = row['field_name']
        
        # Get dashboard(s) for this row
        if row['dashboards'] != 'N/A':
            dashboards = str(row['dashboards']).split(', ')
        else:
            dashboards = ['No Dashboard']
        
        # Create flow for each dashboard this sheet appears in
        for dash in dashboards:
            if dashboard_name != "All Dashboards" and dash != dashboard_name:
                continue
            
            flow = (db, table, column, datasource, workbook_name, dash, sheet, field)
            flow_counts[flow] += 1
    
    # Create nodes and links
    for (db, table, column, datasource, workbook, dashboard, sheet, field), count in flow_counts.items():
        # Create nodes at each level
        db_idx = get_or_create_node(db, 'Database')
        table_idx = get_or_create_node(table, 'Table')
        datasource_idx = get_or_create_node(datasource, 'Datasource')
        workbook_idx = get_or_create_node(workbook, 'Workbook')
        dashboard_idx = get_or_create_node(dashboard, 'Dashboard')
        sheet_idx = get_or_create_node(sheet, 'Sheet')
        field_idx = get_or_create_node(field, 'Field')
        
        # Create links in order: DB → Table → Column → Datasource → Workbook → Dashboard → Sheet → Field
        if column not in ['[Table-level field]', '[No upstream column]', 'N/A']:
            column_idx = get_or_create_node(column, 'Column')
            links.append(('link', db_idx, table_idx, count))
            links.append(('link', table_idx, column_idx, count))
            links.append(('link', column_idx, datasource_idx, count))
        else:
            links.append(('link', db_idx, table_idx, count))
            links.append(('link', table_idx, datasource_idx, count))
        
        links.append(('link', datasource_idx, workbook_idx, count))
        links.append(('link', workbook_idx, dashboard_idx, count))
        links.append(('link', dashboard_idx, sheet_idx, count))
        links.append(('link', sheet_idx, field_idx, count))
    
    # Aggregate duplicate links
    link_aggregates = defaultdict(int)
    for _, source, target, value in links:
        key = (source, target)
        link_aggregates[key] += value
    
    unique_links = [
        {'source': source, 'target': target, 'value': value}
        for (source, target), value in link_aggregates.items()
    ]
    
    # Color nodes by layer
    layer_colors = {
        'Database': '#E74C3C',       # Red
        'Table': '#3498DB',           # Blue
        'Column': '#9B59B6',          # Purple
        'Datasource': '#E67E22',      # Orange
        'Workbook': '#1ABC9C',        # Turquoise
        'Dashboard': '#F39C12',       # Yellow/Gold
        'Sheet': '#16A085',           # Dark Turquoise
        'Field': '#27AE60'            # Green
    }
    
    node_colors = [layer_colors.get(node['layer'], '#95A5A6') for node in nodes]
    node_labels = [node['name'] for node in nodes]
    node_layers = [node['layer'] for node in nodes]
    
    return {
        'nodes': nodes,
        'node_labels': node_labels,
        'node_colors': node_colors,
        'node_layers': node_layers,
        'links': unique_links
    }


def create_interactive_dashboard(df: pd.DataFrame, workbook_name: str = "230901 Partner Dashboards"):
    """Create interactive dashboard with dropdown filter."""
    
    # Get list of dashboards
    dashboards = get_dashboard_list(df)
    dashboards.insert(0, "All Dashboards")  # Add "All" option
    
    print(f"Found {len(dashboards)-1} dashboards")
    
    # Create initial figure with first dashboard
    initial_data = create_sankey_for_dashboard(df, dashboards[0], workbook_name)
    
    if not initial_data:
        print("No data to visualize")
        return None
    
    # Create figure
    fig = go.Figure()
    
    # Add initial Sankey trace
    fig.add_trace(go.Sankey(
        node=dict(
            pad=20,
            thickness=25,
            line=dict(color='white', width=1),
            label=initial_data['node_labels'],
            color=initial_data['node_colors'],
            customdata=initial_data['node_layers'],
            hovertemplate='<b>%{label}</b><br>Type: %{customdata}<br>Connections: %{value}<extra></extra>'
        ),
        link=dict(
            source=[link['source'] for link in initial_data['links']],
            target=[link['target'] for link in initial_data['links']],
            value=[link['value'] for link in initial_data['links']],
            color='rgba(0,0,0,0.2)',
            hovertemplate='%{source.label} → %{target.label}<br>Uses: %{value}<extra></extra>'
        ),
        visible=True
    ))
    
    # Create traces for all other dashboards
    for dashboard in dashboards[1:]:
        data = create_sankey_for_dashboard(df, dashboard, workbook_name)
        if not data:
            continue
        
        fig.add_trace(go.Sankey(
            node=dict(
                pad=20,
                thickness=25,
                line=dict(color='white', width=1),
                label=data['node_labels'],
                color=data['node_colors'],
                customdata=data['node_layers'],
                hovertemplate='<b>%{label}</b><br>Type: %{customdata}<br>Connections: %{value}<extra></extra>'
            ),
            link=dict(
                source=[link['source'] for link in data['links']],
                target=[link['target'] for link in data['links']],
                value=[link['value'] for link in data['links']],
                color='rgba(0,0,0,0.2)',
                hovertemplate='%{source.label} → %{target.label}<br>Uses: %{value}<extra></extra>'
            ),
            visible=False
        ))
    
    # Create dropdown menu
    buttons = []
    for i, dashboard in enumerate(dashboards):
        visible = [False] * len(dashboards)
        visible[i] = True
        
        # Get stats for this dashboard
        data = create_sankey_for_dashboard(df, dashboard, workbook_name)
        node_count = len(data['nodes']) if data else 0
        link_count = len(data['links']) if data else 0
        
        buttons.append(
            dict(
                label=f"{dashboard} ({node_count} nodes, {link_count} flows)",
                method="update",
                args=[
                    {"visible": visible},
                    {"title": f"Tableau Lineage: {dashboard}<br><sub>Database → Table → Column → Datasource → Workbook → Dashboard → Sheet → Field</sub>"}
                ]
            )
        )
    
    # Update layout with dropdown
    fig.update_layout(
        title=f"Tableau Lineage: {dashboards[0]}<br><sub>Database → Table → Column → Datasource → Workbook → Dashboard → Sheet → Field</sub>",
        font=dict(size=11),
        height=900,
        updatemenus=[
            dict(
                active=0,
                buttons=buttons,
                direction="down",
                pad={"r": 10, "t": 10},
                showactive=True,
                x=0.01,
                xanchor="left",
                y=1.15,
                yanchor="top",
                bgcolor="white",
                bordercolor="#CCCCCC",
                borderwidth=2
            )
        ],
        annotations=[
            dict(
                text="Select Dashboard:",
                showarrow=False,
                x=0.01,
                y=1.18,
                xref="paper",
                yref="paper",
                align="left",
                font=dict(size=14, color="#333333")
            )
        ]
    )
    
    # Add legend
    legend_text = (
        "<b>Legend:</b><br>"
        "🔴 Database → 🔵 Table → 🟣 Column → 🟠 Datasource<br>"
        "🟢 Workbook → 🟡 Dashboard → 🔷 Sheet → 🟢 Field"
    )
    
    fig.add_annotation(
        text=legend_text,
        xref="paper", yref="paper",
        x=0.99, y=0.01,
        xanchor="right", yanchor="bottom",
        showarrow=False,
        bgcolor="white",
        bordercolor="#CCCCCC",
        borderwidth=1,
        borderpad=10,
        font=dict(size=10)
    )
    
    return fig


def create_summary_stats(df: pd.DataFrame):
    """Print summary statistics."""
    print("\n" + "="*80)
    print("WORKBOOK SUMMARY")
    print("="*80)
    
    # Overall stats
    print(f"\nTotal field usage records: {len(df)}")
    print(f"Unique fields: {df['field_name'].nunique()}")
    print(f"Unique sheets: {df['sheet_name'].nunique()}")
    print(f"Unique datasources: {df['datasource_name'].nunique()}")
    print(f"Unique databases: {df['database_name'].nunique()}")
    
    # Dashboard breakdown
    dashboards = get_dashboard_list(df)
    print(f"\nDashboards: {len(dashboards)}")
    
    for dashboard in sorted(dashboards)[:10]:  # Show first 10
        count = len(df[df['dashboards'].str.contains(dashboard, case=False, na=False)])
        sheets = df[df['dashboards'].str.contains(dashboard, case=False, na=False)]['sheet_name'].nunique()
        print(f"  - {dashboard}: {count} field uses, {sheets} sheets")
    
    if len(dashboards) > 10:
        print(f"  ... and {len(dashboards)-10} more dashboards")
    
    print("="*80 + "\n")


def main():
    parser = argparse.ArgumentParser(
        description='Interactive Tableau Lineage Dashboard with Dropdown Filter'
    )
    parser.add_argument(
        '--csv',
        default='partner_dashboards_used_fields.csv',
        help='Path to field lineage CSV file'
    )
    parser.add_argument(
        '--workbook',
        default='230901 Partner Dashboards',
        help='Workbook name'
    )
    parser.add_argument(
        '--output',
        default='interactive_lineage_dashboard.html',
        help='Output HTML file path'
    )
    parser.add_argument(
        '--no-browser',
        action='store_true',
        help='Do not open browser automatically'
    )
    
    args = parser.parse_args()
    
    # Load data
    print(f"Loading field lineage from {args.csv}...")
    df = load_field_lineage(args.csv)
    print(f"Loaded {len(df)} field usage records")
    
    # Show summary
    create_summary_stats(df)
    
    # Create dashboard
    print("Creating interactive dashboard...")
    fig = create_interactive_dashboard(df, args.workbook)
    
    if fig is None:
        print("Failed to create visualization")
        return
    
    # Save
    output_path = Path(args.output)
    print(f"Saving to {output_path}...")
    fig.write_html(str(output_path))
    
    print(f"\n✓ Interactive dashboard saved to {output_path}")
    print(f"  File size: {output_path.stat().st_size / 1024:.1f} KB")
    
    if not args.no_browser:
        import webbrowser
        webbrowser.open(f'file://{output_path.absolute()}')
        print(f"  Opened in browser")
    
    print("\n📊 Usage:")
    print("  - Use the dropdown menu at the top to select a dashboard")
    print("  - Hover over nodes and links to see details")
    print("  - Flow goes left to right: Database → Field")
    print("  - Link thickness shows usage frequency")


if __name__ == "__main__":
    main()
