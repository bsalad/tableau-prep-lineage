-- Intermediate model: Ent. Int 987
-- Tableau Prep Node ID: 1f16695d-95c9-4d73-9497-6cd0b084d2fc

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
