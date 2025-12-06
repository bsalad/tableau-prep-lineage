-- Intermediate model: Agg by Ent
-- Tableau Prep Node ID: 52728c63-4e23-48d3-9a81-6c589e374b4d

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
