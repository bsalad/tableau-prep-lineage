-- Intermediate model: Agg_target_hours_by_entity_year
-- Tableau Prep Node ID: e785a5c4-4391-44ab-91f2-4aed3cb791cd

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
