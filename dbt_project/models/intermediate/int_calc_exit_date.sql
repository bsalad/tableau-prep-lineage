-- Intermediate model: calc_exit_date
-- Tableau Prep Node ID: 6c0e26bf-6dba-4a5c-b286-012407062923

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
