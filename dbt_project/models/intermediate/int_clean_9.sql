-- Intermediate model: Clean 9
-- Tableau Prep Node ID: 12f492d6-e967-43f5-b23e-376609aa829e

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
