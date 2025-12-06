-- Intermediate model: Bestand
-- Tableau Prep Node ID: b6ecbfd2-0865-4508-8d5e-0f103670b0a1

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
