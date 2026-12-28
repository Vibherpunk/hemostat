FROM debian:bookworm-slim
WORKDIR /app
COPY hemostat-bin /app/hemostat-bin
RUN chmod +x /app/hemostat-bin
CMD ["/app/hemostat-bin"]
