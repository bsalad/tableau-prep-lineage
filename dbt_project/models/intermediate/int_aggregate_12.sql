-- Intermediate model: Aggregate 12
-- Tableau Prep Node ID: 5ecf4a06-dff3-4296-9fe7-a45ce390369f

{{
    config(
        materialized='view',
        tags=['intermediate']
    )
}}

with source_data as (
    -- TODO: Reference upstream model
    select * from {{ ref('upstream_model') }}
)

select * from source_data
