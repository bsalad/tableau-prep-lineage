-- Intermediate model: Join 10
-- Tableau Prep Node ID: 42ab1893-be41-4942-b846-674d6dab6c7c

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
