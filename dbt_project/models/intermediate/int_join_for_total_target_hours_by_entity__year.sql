-- Intermediate model: join_for_total_target_hours_by_entity & year
-- Tableau Prep Node ID: 60ffdb95-062b-4654-8e73-0a989b3a0cfe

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
