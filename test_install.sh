# Test the package installation
python3 -m pip install -e .

# Test the CLI
tableau-lineage --version
tableau-lineage --help

# Run basic analysis
# tableau-lineage analyze "220406_Flow_HR_Contract_HR_Statistics_DEV copy/flow" --output analysis.json

# Run lineage extraction
# tableau-lineage lineage "220406_Flow_HR_Contract_HR_Statistics_DEV copy/flow" --all-columns --output lineage.json

# Run dbt migration
# tableau-lineage dbt-migrate "220406_Flow_HR_Contract_HR_Statistics_DEV copy/flow" --output ./dbt_project --dialect snowflake

echo "Installation and basic tests complete!"
