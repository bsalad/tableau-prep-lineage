"""Example: Basic lineage extraction."""

from pathlib import Path
from tableau_lineage.lineage import LineageBuilder

# Example usage
def main():
    # Path to your Tableau Prep flow file
    flow_file = Path("your_flow.tfl")

    if not flow_file.exists():
        print(f"Flow file not found: {flow_file}")
        print("Please update the path to point to a valid .tfl file")
        return

    # Build lineage
    print(f"Building lineage for {flow_file}...")
    builder = LineageBuilder(flow_file)
    lineage = builder.build()

    # Print results
    print(f"\nLineage Graph:")
    print(f"  Flow: {lineage.flow_name}")
    print(f"  Total columns: {len(lineage.columns)}")

    # Show first few columns
    print(f"\nFirst 5 columns:")
    for col in lineage.columns[:5]:
        print(f"  • {col.column_name}")
        print(f"    Node: {col.node_name}")
        print(f"    Sources: {', '.join(col.source_columns) if col.source_columns else 'None'}")
        print(f"    Transformations: {len(col.transformations)}")
        print()

    # Export to JSON
    output_file = "lineage_output.json"
    import json
    with open(output_file, "w") as f:
        json.dump(builder.export_to_dict(), f, indent=2)

    print(f"Lineage exported to {output_file}")


if __name__ == "__main__":
    main()
