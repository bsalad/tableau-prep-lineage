-- Intermediate model: Agg by Ent & Date
-- Tableau Prep Node ID: 7223ece0-35c1-4485-b70c-ffdeb94ad6bb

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
