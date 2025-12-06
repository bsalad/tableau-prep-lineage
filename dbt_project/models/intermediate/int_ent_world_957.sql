-- Intermediate model: Ent. World 957
-- Tableau Prep Node ID: 9a801f7d-f4b8-4c0f-a7cd-47f071fdb78a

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
