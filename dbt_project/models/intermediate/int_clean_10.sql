-- Intermediate model: Clean 10
-- Tableau Prep Node ID: 8fd1134c-958f-4ddf-ac35-f9110757fc81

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
