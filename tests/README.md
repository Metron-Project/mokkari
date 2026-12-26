# Testing

These tests use the mokkari requests caching for mocking tests, so tests will
run quickly and not require credentials.

If your code adds a new URL to the cache, set the `METRON_API_TOKEN` environment
variable before running the test and it will be populated in the
`testing_mock.sqlite` database.

At any point you should be able to delete the database, set any credentials, and
run the full test suite to repopulate it (though some of the results might be
different if any of the data has changed at metron.cloud).
