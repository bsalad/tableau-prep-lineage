-- Staging model for spider_EmployeeList 2
-- Source: spider_EmployeeList 2

{{
    config(
        materialized='view',
        tags=['staging']
    )
}}

select *
from {{ source('tableau_prep_source', 'dbo_spider_EmployeeList') }}
