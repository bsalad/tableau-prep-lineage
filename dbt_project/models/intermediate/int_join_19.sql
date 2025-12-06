-- Intermediate model: Join 19
-- Tableau Prep Node ID: 13e0c3d0-439d-40d9-9641-6b24a809e59e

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
