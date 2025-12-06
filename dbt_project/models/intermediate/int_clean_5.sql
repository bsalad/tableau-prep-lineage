-- Intermediate model: Clean 5
-- Tableau Prep Node ID: c4dad505-2cb1-4b0b-833a-1d4421f1e5e9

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
