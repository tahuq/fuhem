FROM python:3.12-slim AS build
RUN pip wheel -w /w .

FROM node AS assets
RUN npm ci

FROM debian:latest
COPY --from=build /w /w
FROM build
