$ErrorActionPreference = "Stop"

$ContainerName = "expense_test_db"
$TestPort = "5433"
$TestDb = "expense_test"
$TestUser = "postgres"
$TestPass = "postgres"

function Remove-TestContainer {
    docker stop $ContainerName 2>$null
    docker rm $ContainerName 2>$null
}

try {
    Write-Host "[test] Starting PostgreSQL test container on port $TestPort..."
    docker run -d `
        --name $ContainerName `
        -e POSTGRES_DB=$TestDb `
        -e POSTGRES_USER=$TestUser `
        -e POSTGRES_PASSWORD=$TestPass `
        -p "${TestPort}:5432" `
        postgres:16-alpine

    Write-Host "[test] Waiting for database to be ready..."
    $ready = $false
    for ($i = 0; $i -lt 30; $i++) {
        $result = docker exec $ContainerName pg_isready -U $TestUser -d $TestDb 2>$null
        if ($LASTEXITCODE -eq 0) { $ready = $true; break }
        Start-Sleep -Seconds 1
    }
    if (-not $ready) { throw "Database did not become ready in time" }
    Write-Host "[test] Database ready."

    $env:TEST_DATABASE_URL = "postgresql+asyncpg://${TestUser}:${TestPass}@localhost:${TestPort}/${TestDb}"
    $env:DATABASE_URL = $env:TEST_DATABASE_URL

    Write-Host "[test] Running Alembic migrations..."
    alembic upgrade head

    Write-Host "[test] Running integration tests..."
    pytest tests/integration/ -v -m integration
    $exitCode = $LASTEXITCODE
} finally {
    Write-Host "[test] Cleaning up test container..."
    Remove-TestContainer
}

exit $exitCode
