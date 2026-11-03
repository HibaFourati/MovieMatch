FROM public.ecr.aws/lambda/python:3.12

COPY backend/requirements.txt ${LAMBDA_TASK_ROOT}/backend/requirements.txt

RUN pip install \
    --no-cache-dir \
    -r ${LAMBDA_TASK_ROOT}/backend/requirements.txt

COPY backend ${LAMBDA_TASK_ROOT}/backend
COPY data/raw ${LAMBDA_TASK_ROOT}/data/raw

CMD ["backend.api.handler"]