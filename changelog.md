# Changelog

- Refactored the `MedicalDischarge`, `GeneralMessage`, and `MessageForTransport` dialogs to improve code organization, readability, and maintainability.
- Improved Singleton instance management to ensure safer dialog initialization and destruction.
- Standardized field validation and message formatting across dialogs.
- Improved date and time field handling in the `MessageForTransport` dialog.
- Improved configuration access by centralizing settings retrieval through dedicated getters and setters.
- Reorganized configuration initialization to ensure the add-on configuration section is registered before accessing its values.
- Improved phone number format handling through centralized configuration settings.
- Updated type annotations to improve compatibility with Pyright and static type checking.

## Fixed

- Fixed configuration initialization issues that could prevent the SIRA add-on from loading.
- Fixed Singleton type annotation issues reported by Pyright.
- Improved handling of required fields in message dialogs.
- Fixed inconsistencies in dialog field validation and focus management.

## Maintenance

- Improved code consistency and adherence to Python coding standards.
- Applied Ruff linting and formatting.
- Successfully passed all configured pre-commit checks, including Python AST validation and Pyright type checking.
