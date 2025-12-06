-- Intermediate model: Join 20
-- Tableau Prep Node ID: ad750517-516f-4dbd-a965-f02a7668eaf3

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
