-- Intermediate model: Join 25
-- Tableau Prep Node ID: 054bc87d-5e64-48af-bb3a-e907a9b26aec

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
