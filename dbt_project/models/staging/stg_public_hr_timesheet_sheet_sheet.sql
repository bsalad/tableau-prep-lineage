-- Staging model for hr_timesheet_sheet_sheet
-- Source: hr_timesheet_sheet_sheet

{{
    config(
        materialized='view',
        tags=['staging']
    )
}}

select *
from {{ source('tableau_prep_source', 'public_hr_timesheet_sheet_sheet') }}
