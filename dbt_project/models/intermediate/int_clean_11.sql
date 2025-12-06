-- Intermediate model: Clean 11
-- Tableau Prep Node ID: ba1bc7eb-5a97-4447-a84d-fd09f25d8302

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
