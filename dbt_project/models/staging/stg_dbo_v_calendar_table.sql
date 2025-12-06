-- Staging model for v_calendar_table
-- Source: v_calendar_table

{{
    config(
        materialized='view',
        tags=['staging']
    )
}}

select *
from {{ source('tableau_prep_source', 'dbo_v_calendar_table') }}
