-- Intermediate model: Clean 16
-- Tableau Prep Node ID: a3394f7e-4d47-4f9d-899f-271134ce4583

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
