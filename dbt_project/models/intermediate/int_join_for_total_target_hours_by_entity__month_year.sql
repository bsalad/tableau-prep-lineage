-- Intermediate model: join_for_total_target_hours_by_entity_&_month_year
-- Tableau Prep Node ID: 873ec1c9-6149-493d-909d-79e52d0d1475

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
