-- Intermediate model: Ent. Forum 958
-- Tableau Prep Node ID: 2d58734f-d4fd-4192-9bb0-16d96c67c79f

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
