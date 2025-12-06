-- Intermediate model: EMP ID
-- Tableau Prep Node ID: 2ec37206-8b04-4b6e-b76c-2bd6b6dcf28e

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
