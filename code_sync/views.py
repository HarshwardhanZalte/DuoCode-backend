"""Code execution sandbox and REST views."""
import subprocess
import tempfile
import os
import time
from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import serializers
from .models import CodeSession, CodeExecution


class CodeSessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = CodeSession
        fields = ['id', 'title', 'language', 'content_snapshot', 'created_by', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_by', 'created_at', 'updated_at']


class CodeSessionListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = CodeSessionSerializer

    def get_queryset(self):
        return CodeSession.objects.select_related('created_by').order_by('-updated_at')

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class CodeSessionDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = CodeSessionSerializer
    queryset = CodeSession.objects.all()
    lookup_field = 'id'


LANGUAGE_CONFIG = {
    'python': {
        'ext': '.py',
        'cmd': ['python', '-c'],
        'use_file': True,
        'file_cmd': ['python'],
    },
    'javascript': {
        'ext': '.js',
        'cmd': ['node', '-e'],
        'use_file': True,
        'file_cmd': ['node'],
    },
    'cpp': {
        'ext': '.cpp',
        'compile': ['g++', '-o', '{out}', '{src}'],
        'run': ['{out}'],
        'use_file': True,
    },
}


class CodeExecuteView(APIView):
    """Sandbox code execution with timeout."""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        code = request.data.get('code', '')
        language = request.data.get('language', 'python').lower()
        session_id = request.data.get('session_id')

        if not code.strip():
            return Response({'stdout': '', 'stderr': 'No code provided.', 'exit_code': 1})

        config = LANGUAGE_CONFIG.get(language)
        if not config:
            return Response({'error': f'Language {language} not supported.'}, status=400)

        start = time.time()
        stdout, stderr, exit_code = '', '', 1

        with tempfile.TemporaryDirectory() as tmpdir:
            src_path = os.path.join(tmpdir, f'code{config["ext"]}')
            with open(src_path, 'w', encoding='utf-8') as f:
                f.write(code)

            try:
                if language == 'cpp':
                    out_path = os.path.join(tmpdir, 'output')
                    compile_cmd = [c.replace('{out}', out_path).replace('{src}', src_path) for c in config['compile']]
                    compile_result = subprocess.run(
                        compile_cmd, capture_output=True, text=True, timeout=10
                    )
                    if compile_result.returncode != 0:
                        return Response({
                            'stdout': '',
                            'stderr': compile_result.stderr,
                            'exit_code': compile_result.returncode,
                            'execution_time_ms': int((time.time() - start) * 1000),
                        })
                    run_cmd = [c.replace('{out}', out_path) for c in config['run']]
                    result = subprocess.run(run_cmd, capture_output=True, text=True, timeout=10, cwd=tmpdir)
                else:
                    run_cmd = config['file_cmd'] + [src_path]
                    result = subprocess.run(run_cmd, capture_output=True, text=True, timeout=10, cwd=tmpdir)

                stdout = result.stdout[:10000]  # limit output
                stderr = result.stderr[:5000]
                exit_code = result.returncode

            except subprocess.TimeoutExpired:
                stderr = 'Execution timed out (10s limit).'
                exit_code = 124
            except FileNotFoundError as e:
                stderr = f'Runtime not found: {e}. Make sure the required runtime is installed.'
                exit_code = 127
            except Exception as e:
                stderr = str(e)
                exit_code = 1

        exec_time = int((time.time() - start) * 1000)

        # Save execution record
        session = None
        if session_id:
            try:
                session = CodeSession.objects.get(id=session_id)
            except CodeSession.DoesNotExist:
                pass

        CodeExecution.objects.create(
            session=session,
            language=language,
            code=code,
            stdout=stdout,
            stderr=stderr,
            exit_code=exit_code,
            executed_by=request.user,
            execution_time_ms=exec_time,
        )

        return Response({
            'stdout': stdout,
            'stderr': stderr,
            'exit_code': exit_code,
            'execution_time_ms': exec_time,
        })
