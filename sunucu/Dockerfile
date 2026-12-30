# Resmi rustdesk-server 1.1.17 ve üyelik denetimi.
FROM rust:1-bookworm AS derle
RUN apt-get update && apt-get install -y --no-install-recommends python3 git
WORKDIR /k
RUN git clone https://github.com/rustdesk/rustdesk-server . \
 && git checkout 27dc6db47ff64aa03e8cfafdefcae7bb5ecd2441 && git submodule update --init
COPY yamala.py uyelik.rs /yama/
RUN python3 /yama/yamala.py . && cargo test --release --lib uyelik && cargo build --release --bins

FROM debian:bookworm-slim
COPY --from=derle /k/target/release/hbbs /k/target/release/hbbr /usr/bin/
WORKDIR /root
