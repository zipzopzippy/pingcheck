# Pingcheck

A small docker container that pings a network target, and notifies when it stops responding.

## Features

* **Configurable Webhook + SMTP server:** Set your own notification targets.
* **Notifies Twice:** Once when it drops out, and another time when its back. Reports the duration + start/end times of the outage.
* **Lightweight:** Built on python3.12-slim, runs with minimal memory + cpu overhead.

## Getting Started

### Prerequisites

* Docker 29.10.2+

### Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/zipzopzippy/pingcheck.git
   ```
2. Navigate to the project directory:
   ```bash
   cd pingcheck
   ```
3. Copy `config.example.json` to `config.json` and configure:
    (Remember to remove any blocks that you don't need (webhook/email))
   ```bash
   mv config.example.json config.json
   nano config.json
   ```
4. Build container:
   ```bash
   docker compose build
   ```
5. Run!
   ```bash
   docker compose up -d
   ```

## Usage

Monitor your webhook channel and specified email address for outages! Suggested usage is to deploy on a remote server and monitor another for internet outages.

## License

Distributed under the MIT License.