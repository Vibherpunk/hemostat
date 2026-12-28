FROM scratch
COPY bin/ /bin/
COPY usr/ /usr/
COPY lib/ /lib/
COPY lib64/ /lib64/
COPY --chown=10001:10001 home/tester/ /home/tester/
COPY --chown=10001:10001 work/ /work/
COPY test.sh /test.sh
ENV HOME=/home/tester PATH=/home/tester/.blood/bin:/usr/bin:/bin
USER 10001:10001
WORKDIR /work/hemostat
ENTRYPOINT ["/bin/bash", "/test.sh"]
