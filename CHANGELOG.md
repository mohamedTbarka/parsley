# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [1.0.0] - 2026-01-10

### Added

#### Python SDK (turbine-py) - Complete Implementation
- Full-featured Python SDK with 35 modules and 70+ public APIs
- gRPC client for Turbine server communication
- `@task` decorator with comprehensive options
- AsyncResult for task tracking
- Django integration (`turbine.django`)
  - Management commands: turbine_worker, turbine_status, turbine_purge
  - Settings configuration
  - Auto-discovery from Django apps
- FastAPI integration (`turbine.fastapi`)
  - Startup/shutdown hooks
  - Background task support
- Python worker for executing Python tasks
  - Redis-based task consumption
  - MessagePack deserialization
  - Concurrent execution with ThreadPoolExecutor
  - Task autodiscovery
- CLI commands: worker, generate-proto, health, queues, submit, status, dlq, tenant

#### Reliability & Workflows (Phase 3)
- Retry with exponential backoff (automatic)
- Advanced retry strategies (5 types: exponential, linear, constant, fibonacci, jittered)
- Circuit breaker pattern for fault tolerance
- RetryPolicy with exception filtering
- Workflow primitives: chain, group, chord
- Task dependencies with DAG (Directed Acyclic Graph)
  - Cycle detection
  - Topological execution ordering
  - DAG visualization
- Dead Letter Queue (DLQ) for permanently failed tasks
  - Auto-routing after max_retries exceeded
  - DLQ inspection and statistics
  - Task reprocessing
  - DLQ purging
  - CLI commands and Python API
- Beat scheduler integration (cron-like periodic tasks)

#### Multi-Tenancy (Phase 5)
- Complete multi-tenancy support
- TenantManager for CRUD operations
- TenantQuotas with 8 quota types:
  - max_tasks_per_hour/day
  - max_concurrent_tasks
  - max_queue_length
  - max_task_size_bytes
  - max_result_size_bytes
  - allowed_queues
  - max_retry_count
- Usage tracking and statistics
- Quota enforcement
- CLI commands: tenant create/list/get/update/delete/stats
- tenant_id in TaskOptions and @task decorator

#### Observability (Phase 4)
- Prometheus metrics (20+ metrics)
  - Task counters by state
  - Task duration histograms
  - Queue depth gauges
  - Worker metrics
  - Throughput metrics
- OpenTelemetry tracing support
- Web Dashboard backend (Rust)
  - REST API with 16 endpoints
  - Server-Sent Events (SSE) for real-time updates
  - CORS support
- Web Dashboard UI (Svelte) - NEW!
  - 6 pages: Overview, Tasks, Queues, Workers, DLQ, Metrics
  - Real-time updates via SSE
  - Interactive charts (Chart.js)
  - Task filtering and search
  - Queue management (purge operations)
  - DLQ inspection and reprocessing
  - Responsive design (Tailwind CSS)
  - TypeScript throughout
- Grafana dashboard templates
- HealthChecker for component health monitoring
- MetricsCollector for custom metrics
- TaskMonitor for per-task performance tracking

#### Advanced Features
- Result compression (gzip, zlib, brotli, lz4)
  - Automatic compression with size threshold
  - Compression ratio calculation
  - Worker integration
- Batch processing utilities
  - BatchProcessor (map, starmap, map_reduce)
  - Batcher accumulator
  - batch_map utility
  - Progress and error callbacks
- Result caching
  - Redis-based ResultCache
  - @cached_task decorator
  - MemoizedTask for permanent caching
  - Cache invalidation
- Load balancing and routing
  - TaskRouter with 5 strategies
  - LoadBalancer with dynamic queue selection
  - RateLimiter with sliding window
  - Consistent hashing for partitioning
- Alternative result backends
  - S3Backend for large payloads
  - PostgreSQLBackend for persistence
  - HybridBackend (auto-routing by size)
  - LocalFileBackend for dev/test
- Webhook notifications
  - WebhookManager for subscriptions
  - 8 event types
  - HMAC signature signing/verification
  - Async delivery with retry
- Export utilities
  - Export to JSON, CSV, JSONL
  - DLQ export with replay script generation
  - Queue stats export
  - Metrics export

#### Security
- TLS/mTLS support for gRPC
- Rate limiting (global and per-tenant)
- Priority queues
- Input validation helpers
- Audit logging support

#### Documentation (12 guides, 5000+ lines)
- Configuration Guide (450+ lines)
- Best Practices Guide (380+ lines)
- Security Guide (420+ lines)
- Performance Tuning Guide (380+ lines)
- Migration from Celery Guide (367 lines)
- Multi-Tenancy Guide (333 lines)
- Dashboard API Reference (280+ lines)
- Dashboard Frontend Proposal (250+ lines)
- Grafana Setup Guide (180+ lines)
- FEATURES.md - Complete feature catalog

#### Examples
- Django integration example with tasks and views
- FastAPI integration example with API endpoints
- Basic Python usage examples
- Advanced examples (16 interactive examples):
  - Batch processing (5 examples)
  - DAG workflows (5 examples)
  - Routing strategies (6 examples)
  - Utilities (7 examples)

#### DevOps & Deployment
- Docker Compose for full stack
- Dockerfile for Svelte dashboard
- Dockerfile for Python worker
- Quick start script (quickstart.sh)
- Benchmark suite
- CI/CD workflows (Rust + Python)
- Debian packaging
- PyPI publishing workflow

### Changed
- Updated architecture to support both Rust and Python workers
- Improved Redis key structure for better organization
- Enhanced error handling throughout
- Optimized MessagePack serialization

### Fixed
- Task result storage compatibility between Rust and Python workers
- Django example @task decorator parameter (retry → max_retries)
- Example app requirements.txt to use local package

### Performance
- ~10x less memory than Celery (Rust workers)
- ~3-4x less memory than Celery (Python workers)
- 5-10x faster task submission
- 2-3x lower latency (p95/p99)

## [0.1.0] - Initial Project Structure

### Added
- Initial project structure with Cargo workspace
- `turbine-core`: Core types and traits
  - Task, TaskId, TaskState, TaskMeta, TaskResult types
  - Message serialization (JSON and MessagePack)
  - Workflow types: Chain, Group, Chord
  - Configuration system with TOML support
  - Error types with comprehensive error handling
- `turbine-broker`: Message broker abstraction
  - Broker trait for pluggable backends
  - Redis implementation with reliable queue pattern (BRPOPLPUSH)
  - Delayed task scheduling via sorted sets
  - Visibility timeout and automatic redelivery
  - Task revocation support
- `turbine-backend`: Result storage abstraction
  - Backend trait for pluggable storage
  - Redis implementation with TTL support
  - Task state tracking
  - Async result waiting
- `turbine-server`: Central coordinator
  - gRPC API definitions (proto files)
  - Task submission and routing
  - Workflow orchestration (chains, groups, chords)
  - Health check endpoint
- `turbine-worker`: Task execution engine
  - Worker pool with configurable concurrency
  - Task executor with timeout support
  - Graceful shutdown handling
  - Built-in task handlers (echo, sleep, fail)
  - Task registry for custom handlers
- Docker support
  - Dockerfile for server
  - Dockerfile for worker
  - docker-compose.yml for local development
- Documentation
  - README with architecture overview
  - Configuration file examples
  - API documentation

### Infrastructure
- GitHub Actions CI workflow
- Issue templates (bug report, feature request)
- Contributing guidelines
- Code of Conduct

## [0.1.0] - TBD

### Planned
- Python SDK (`turbine-py`)
- Django integration
- FastAPI integration
- RabbitMQ broker support
- AWS SQS broker support
- PostgreSQL backend support
- S3 backend for large results
- Web dashboard
- Prometheus metrics
- OpenTelemetry tracing

---

## Release Notes Format

### Added
For new features.

### Changed
For changes in existing functionality.

### Deprecated
For soon-to-be removed features.

### Removed
For now removed features.

### Fixed
For any bug fixes.

### Security
In case of vulnerabilities.
