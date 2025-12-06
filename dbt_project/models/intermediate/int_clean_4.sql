-- Intermediate model: Clean 4
-- Tableau Prep Node ID: a4908d05-b8b7-4638-8a32-499c2cdcb0ca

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
