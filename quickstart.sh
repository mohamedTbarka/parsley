#!/bin/bash
#
# Turbine Quick Start Script
#
# This script helps you quickly set up and run Turbine with all components.
#

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

print_header() {
    echo -e "${BLUE}"
    echo "╔════════════════════════════════════════════════════════════════╗"
    echo "║                     TURBINE QUICK START                        ║"
    echo "║              High-Performance Task Queue System                ║"
    echo "╚════════════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
}

print_step() {
    echo -e "${GREEN}▶${NC} $1"
}

print_error() {
    echo -e "${RED}✗${NC} $1"
}

print_success() {
    echo -e "${GREEN}✓${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}⚠${NC} $1"
}

check_dependencies() {
    print_step "Checking dependencies..."

    local missing=0

    # Check Docker
    if ! command -v docker &> /dev/null; then
        print_error "Docker not found. Please install Docker."
        missing=1
    else
        print_success "Docker found"
    fi

    # Check Docker Compose
    if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
        print_error "Docker Compose not found. Please install Docker Compose."
        missing=1
    else
        print_success "Docker Compose found"
    fi

    if [ $missing -eq 1 ]; then
        echo
        echo "Please install missing dependencies and try again."
        exit 1
    fi

    echo
}

start_services() {
    print_step "Starting Turbine services..."
    echo

    # Start core services
    docker-compose up -d redis turbine-server turbine-worker

    echo
    print_success "Services started!"
    echo

    # Wait for services to be healthy
    print_step "Waiting for services to be ready..."
    sleep 5

    # Check Redis
    if docker-compose exec -T redis redis-cli ping > /dev/null 2>&1; then
        print_success "Redis is ready"
    else
        print_warning "Redis may not be ready yet"
    fi

    # Check Turbine server
    if curl -s http://localhost:8080/api/health > /dev/null 2>&1; then
        print_success "Turbine server is ready"
    else
        print_warning "Turbine server may not be ready yet"
    fi

    echo
}

start_dashboard() {
    print_step "Starting dashboard..."
    docker-compose up -d dashboard

    echo
    print_success "Dashboard started!"
    echo
}

start_monitoring() {
    print_step "Starting monitoring stack (Prometheus + Grafana)..."
    docker-compose --profile monitoring up -d prometheus grafana

    echo
    print_success "Monitoring stack started!"
    echo
}

show_info() {
    echo -e "${BLUE}════════════════════════════════════════════════════════════════${NC}"
    echo -e "${GREEN}Turbine is now running!${NC}"
    echo -e "${BLUE}════════════════════════════════════════════════════════════════${NC}"
    echo
    echo "Services:"
    echo "  🔧 Turbine Server (gRPC):  http://localhost:50051"
    echo "  🌐 Turbine API (REST):     http://localhost:8080"
    echo "  📊 Dashboard UI:           http://localhost:3000"
    echo "  📈 Prometheus:             http://localhost:9091"
    echo "  📊 Grafana:                http://localhost:3001"
    echo "     (username: admin, password: admin)"
    echo
    echo "Useful commands:"
    echo "  View logs:         docker-compose logs -f"
    echo "  Stop services:     docker-compose down"
    echo "  Restart:           docker-compose restart"
    echo
    echo "Next steps:"
    echo "  1. Open the dashboard:     http://localhost:3000"
    echo "  2. Check server health:    curl http://localhost:8080/api/health"
    echo "  3. Try Python SDK:         cd examples/python && python basic_usage.py"
    echo "  4. View logs:              docker-compose logs -f turbine-server"
    echo
}

main() {
    print_header

    # Parse arguments
    INSTALL_MONITORING=false
    INSTALL_DASHBOARD=true

    while [[ $# -gt 0 ]]; do
        case $1 in
            --monitoring)
                INSTALL_MONITORING=true
                shift
                ;;
            --no-dashboard)
                INSTALL_DASHBOARD=false
                shift
                ;;
            --help|-h)
                echo "Usage: $0 [OPTIONS]"
                echo
                echo "Options:"
                echo "  --monitoring      Install Prometheus and Grafana"
                echo "  --no-dashboard    Skip dashboard installation"
                echo "  --help            Show this help message"
                echo
                exit 0
                ;;
            *)
                echo "Unknown option: $1"
                echo "Use --help for usage information"
                exit 1
                ;;
        esac
    done

    check_dependencies
    start_services

    if [ "$INSTALL_DASHBOARD" = true ]; then
        start_dashboard
    fi

    if [ "$INSTALL_MONITORING" = true ]; then
        start_monitoring
    fi

    show_info
}

main "$@"
