"""
Sankey Diagram for Tableau Field Lineage

Creates a clear flow diagram showing: Database → Table → Column → Datasource → Field → Sheet → Dashboard
Much cleaner than the network graph for understanding data lineage.
"""

import pandas as pd
import plotly.graph_objects as go
import argparse
from pathlib import Path
from collections import defaultdict


def load_field_lineage(csv_path: str) -> pd.DataFrame:
    """Load the field lineage CSV."""
    df = pd.read_csv(csv_path)
    # Clean up NaN values
    df = df.fillna('N/A')
    return df


def create_sankey_diagram(df: pd.DataFrame, field_filter: str = None, max_sheets: int = 20) -> go.Figure:
    """
    Create a Sankey diagram showing field lineage flow.
    
    Args:
        df: DataFrame with field lineage
        field_filter: Optional field name to filter by
        max_sheets: Maximum number of sheets to show (to avoid overcrowding)
    """
    
    # Filter data if field_filter provided
    if field_filter:
        df = df[df['field_name'].str.contains(field_filter, case=False, na=False)]
        if df.empty:
            print(f"No fields found matching '{field_filter}'")
            return None
    
    # Limit to top sheets by usage to keep diagram readable
    if len(df) > max_sheets:
        top_sheets = df['sheet_name'].value_counts().head(max_sheets).index
        df = df[df['sheet_name'].isin(top_sheets)]
        print(f"Showing top {max_sheets} sheets by field usage")
    
    # Build node list and links
    nodes = []
    node_dict = {}  # name -> index
    links = []
    
    def get_or_create_node(name: str, layer: str) -> int:
        """Get node index, creating if doesn't exist."""
        if name not in node_dict:
            node_dict[name] = len(nodes)
            nodes.append({'name': name, 'layer': layer})
        return node_dict[name]
    
    # Track flows to count link values
    flow_counts = defaultdict(int)
    
    for _, row in df.iterrows():
        # Skip rows without proper lineage
        if row['database_name'] == 'N/A' or row['table_name'] == 'N/A':
            continue
        
        # Create nodes for each level
        db = row['database_name']
        table = f"{row['schema']}.{row['table_name']}" if row['schema'] != 'N/A' else row['table_name']
        column = row['column_name']
        datasource = row['datasource_name']
        field = row['field_name']
        sheet = row['sheet_name']
        
        # Track flow
        flow = (db, table, column, datasource, field, sheet)
        flow_counts[flow] += 1
    
    # Create nodes and links from flows
    for (db, table, column, datasource, field, sheet), count in flow_counts.items():
        # Get or create nodes
        db_idx = get_or_create_node(db, 'database')
        table_idx = get_or_create_node(table, 'table')
        datasource_idx = get_or_create_node(datasource, 'datasource')
        field_idx = get_or_create_node(field, 'field')
        sheet_idx = get_or_create_node(sheet, 'sheet')
        
        # Create links (skip column level if it's a calculated field)
        if column not in ['[Table-level field]', '[No upstream column]', 'N/A']:
            column_idx = get_or_create_node(column, 'column')
            links.append({'source': db_idx, 'target': table_idx, 'value': count})
            links.append({'source': table_idx, 'target': column_idx, 'value': count})
            links.append({'source': column_idx, 'target': datasource_idx, 'value': count})
        else:
            links.append({'source': db_idx, 'target': table_idx, 'value': count})
            links.append({'source': table_idx, 'target': datasource_idx, 'value': count})
        
        links.append({'source': datasource_idx, 'target': field_idx, 'value': count})
        links.append({'source': field_idx, 'target': sheet_idx, 'value': count})
    
    # Add dashboard links
    for _, row in df.iterrows():
        if row['dashboards'] != 'N/A':
            sheet = row['sheet_name']
            if sheet in node_dict:
                sheet_idx = node_dict[sheet]
                for dashboard in str(row['dashboards']).split(', '):
                    dashboard_idx = get_or_create_node(dashboard, 'dashboard')
                    # Check if link already exists
                    link_exists = any(
                        l['source'] == sheet_idx and l['target'] == dashboard_idx 
                        for l in links
                    )
                    if not link_exists:
                        links.append({'source': sheet_idx, 'target': dashboard_idx, 'value': 1})
    
    # Aggregate duplicate links
    link_aggregates = defaultdict(int)
    for link in links:
        key = (link['source'], link['target'])
        link_aggregates[key] += link['value']
    
    unique_links = [
        {'source': source, 'target': target, 'value': value}
        for (source, target), value in link_aggregates.items()
    ]
    
    # Color nodes by layer
    layer_colors = {
        'database': '#FF6B6B',      # Red
        'table': '#4ECDC4',          # Teal
        'column': '#45B7D1',         # Light Blue
        'datasource': '#FFA07A',     # Light Salmon
        'field': '#98D8C8',          # Mint
        'sheet': '#F7DC6F',          # Yellow
        'dashboard': '#BB8FCE'       # Purple
    }
    
    node_colors = [layer_colors.get(node['layer'], '#888888') for node in nodes]
    node_labels = [node['name'] for node in nodes]
    
    # Create Sankey diagram
    fig = go.Figure(data=[go.Sankey(
        node=dict(
            pad=15,
            thickness=20,
            line=dict(color='white', width=0.5),
            label=node_labels,
            color=node_colors,
            customdata=[node['layer'] for node in nodes],
            hovertemplate='%{label}<br>Type: %{customdata}<br>Connections: %{value}<extra></extra>'
        ),
        link=dict(
            source=[link['source'] for link in unique_links],
            target=[link['target'] for link in unique_links],
            value=[link['value'] for link in unique_links],
            hovertemplate='%{source.label} → %{target.label}<br>Uses: %{value}<extra></extra>'
        )
    )])
    
    # Update layout
    title = "Tableau Field Lineage Flow"
    if field_filter:
        title += f" - '{field_filter}'"
    
    fig.update_layout(
        title=dict(
            text=title,
            font=dict(size=24)
        ),
        font=dict(size=12),
        height=800,
        margin=dict(l=20, r=20, t=80, b=20)
    )
    
    # Print summary
    print(f"\n{'='*80}")
    print(f"LINEAGE FLOW SUMMARY")
    if field_filter:
        print(f"Filtered by: '{field_filter}'")
    print(f"{'='*80}")
    
    layer_counts = defaultdict(int)
    for node in nodes:
        layer_counts[node['layer']] += 1
    
    print("\nLevels in lineage:")
    for layer in ['database', 'table', 'column', 'datasource', 'field', 'sheet', 'dashboard']:
        count = layer_counts.get(layer, 0)
        if count > 0:
            print(f"  {layer.capitalize()}: {count}")
    
    print(f"\nTotal nodes: {len(nodes)}")
    print(f"Total connections: {len(unique_links)}")
    print(f"{'='*80}\n")
    
    return fig


def create_simple_table_view(df: pd.DataFrame, field_filter: str = None) -> go.Figure:
    """Create a simple table view of the lineage."""
    
    if field_filter:
        df = df[df['field_name'].str.contains(field_filter, case=False, na=False)]
    
    # Select key columns
    table_df = df[[
        'database_name', 'table_name', 'column_name', 
        'datasource_name', 'field_name', 'sheet_name', 'dashboards'
    ]].copy()
    
    # Rename for display
    table_df.columns = ['Database', 'Table', 'Column', 'Datasource', 'Field', 'Sheet', 'Dashboards']
    
    # Create table
    fig = go.Figure(data=[go.Table(
        header=dict(
            values=list(table_df.columns),
            fill_color='paleturquoise',
            align='left',
            font=dict(size=12, color='black')
        ),
        cells=dict(
            values=[table_df[col] for col in table_df.columns],
            fill_color='lavender',
            align='left',
            font=dict(size=11)
        )
    )])
    
    title = "Field Lineage Table"
    if field_filter:
        title += f" - '{field_filter}'"
    
    fig.update_layout(
        title=title,
        height=800
    )
    
    return fig


def main():
    parser = argparse.ArgumentParser(description='Visualize Tableau field lineage with Sankey diagram')
    parser.add_argument(
        '--csv',
        default='partner_dashboards_used_fields.csv',
        help='Path to field lineage CSV file'
    )
    parser.add_argument(
        '--field',
        default=None,
        help='Filter by field name (case-insensitive substring match)'
    )
    parser.add_argument(
        '--output',
        default='field_lineage_sankey.html',
        help='Output HTML file path'
    )
    parser.add_argument(
        '--max-sheets',
        type=int,
        default=20,
        help='Maximum number of sheets to show (default: 20)'
    )
    parser.add_argument(
        '--table',
        action='store_true',
        help='Create table view instead of Sankey diagram'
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
    
    if args.field:
        matching = df[df['field_name'].str.contains(args.field, case=False, na=False)]
        print(f"Found {len(matching)} records matching '{args.field}'")
        unique_fields = matching['field_name'].unique()
        print(f"Unique fields: {', '.join(unique_fields[:5])}")
    
    # Create visualization
    if args.table:
        print("\nCreating table view...")
        fig = create_simple_table_view(df, args.field)
    else:
        print("\nCreating Sankey diagram...")
        fig = create_sankey_diagram(df, args.field, args.max_sheets)
    
    if fig is None:
        return
    
    # Save
    output_path = Path(args.output)
    print(f"Saving to {output_path}...")
    fig.write_html(str(output_path))
    
    print(f"\n✓ Visualization saved to {output_path}")
    print(f"  File size: {output_path.stat().st_size / 1024:.1f} KB")
    
    if not args.no_browser:
        import webbrowser
        webbrowser.open(f'file://{output_path.absolute()}')
        print(f"  Opened in browser")
    
    print("\nUsage tips:")
    print("  - Hover over nodes and links to see details")
    print("  - Links show data flow from left (database) to right (dashboard)")
    print("  - Link thickness represents number of uses")
    print("\nExample commands:")
    print(f"  python {Path(__file__).name} --field 'Project'")
    print(f"  python {Path(__file__).name} --field 'Employee' --max-sheets 10")
    print(f"  python {Path(__file__).name} --field 'Budget' --table")


if __name__ == "__main__":
    main()
