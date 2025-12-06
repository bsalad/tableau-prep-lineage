"""Example: Migrate Tableau Prep flow to dbt."""

from pathlib import Path
from tableau_lineage.dbt import DbtTranslator


def main():
    # Path to your Tableau Prep flow file
    flow_file = Path("your_flow.tfl")
    output_dir = Path("./my_dbt_project")

    if not flow_file.exists():
        print(f"Flow file not found: {flow_file}")
        print("Please update the path to point to a valid .tfl file")
        return

    # Create translator
    translator = DbtTranslator(
        flow_path=flow_file,
        output_dir=output_dir,
        dialect="snowflake",  # or 'bigquery', 'postgres', 'redshift'
        generate_tests=True,
        generate_docs=True,
    )

    # Translate
    print(f"Migrating {flow_file} to dbt...")
    result = translator.translate()

    print(f"\nMigration complete!")
    print(f"  Output directory: {result['output_dir']}")
    print(f"  Staging models: {result['staging_models']}")
    print(f"  Intermediate models: {result['intermediate_models']}")
    print(f"  Mart models: {result['mart_models']}")

    print(f"\nNext steps:")
    print(f"  1. cd {output_dir}")
    print(f"  2. Configure your profiles.yml")
    print(f"  3. Review and update generated SQL")
    print(f"  4. Run: dbt compile")
    print(f"  5. Run: dbt run")


if __name__ == "__main__":
    main()
