-- Intermediate model: timesheet
-- Tableau Prep Node ID: 789b64b3-200f-43cc-8c06-4f5da74f289a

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
