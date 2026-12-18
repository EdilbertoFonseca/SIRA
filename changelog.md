# Changelog

## Features

* Navigation and Workflow: Added support for navigating through message and discharge form fields using the `Enter` key.
    * Automation: Implemented automatic trigger of the save action when reaching the final form field.

## Build and Infrastructure Improvements

* Library Unification: Standardized dependency loading by moving all library files (Python, SQLite, masked control, and wxPython utilities) from the `lib64` folder to the standard `lib` directory.
* Dependency Updates: Updated the masked control and utility tools to their latest versions.
