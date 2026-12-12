#!/usr/bin/env python
"""Create database tables using SQLAlchemy Core."""

from sqlalchemy import create_engine, MetaData, Table, Column, String, Integer, DateTime, Text, UUID, Boolean, JSON, Enum, ForeignKey, Index, Float
from sqlalchemy.sql import func
import enum
import os

# Define all enum types
user_role_enum = enum.Enum('userrole', ['admin', 'annotator', 'viewer'])
project_status_enum = enum.Enum('projectstatus', ['active', 'completed', 'archived', 'cancelled'])
project_category_enum = enum.Enum('projectcategory', [
    'General LLM Evaluation', 'Coding Evaluation', 'Mathematical Reasoning',
    'Question Answering', 'Summarization', 'Translation', 'Multilingual Evaluation',
    'Instruction Following'
])
model_category_enum = enum.Enum('modelcategory', ['GPT-family', 'Claude-family', 'Gemini-family', 'Llama-family', 'Custom'])
model_status_enum = enum.Enum('modelstatus', ['active', 'inactive', 'deprecated'])
dataset_status_enum = enum.Enum('datasetstatus', ['uploading', 'processing', 'ready', 'failed'])
import_status_enum = enum.Enum('importstatus', ['pending', 'completed', 'failed', 'partial'])
test_case_status_enum = enum.Enum('testcasestatus', ['pending', 'in_progress', 'completed', 'skipped'])
annotation_status_enum = enum.Enum('annotationstatus', ['pending', 'in_progress', 'submitted', 'approved', 'rejected'])
annotation_type_enum = enum.Enum('annotationtype', ['full', 'draft', 'quick'])
evaluation_run_status_enum = enum.Enum('evaluationrunstatus', ['pending', 'in_progress', 'completed', 'failed'])
criterion_type_enum = enum.Enum('criteriontype', ['numeric', 'ordinal', 'binary'])
hallucination_type_enum = enum.Enum('hallucinationtype', ['unsupported_claim', 'contradicted_claim', 'missing_citation', 'unverifiable_statement', 'incorrect_reference'])
audit_action_enum = enum.Enum('auditaction', ['create', 'update', 'delete', 'login', 'logout', 'evaluate', 'annotate', 'export', 'configure'])

metadata = MetaData()

# Users table
users = Table(
    'users', metadata,
    Column('id', UUID(), primary_key=True),
    Column('email', String(255), unique=True, nullable=False),
    Column('full_name', String(255)),
    Column('hashed_password', String(255), nullable=False),
    Column('role', Enum(user_role_enum), server_default='viewer', nullable=False),
    Column('is_active', Boolean, server_default='true', nullable=False),
    Column('is_superuser', Boolean, server_default='false', nullable=False),
    Column('last_login', DateTime(timezone=True), nullable=True),
    Column('created_at', DateTime(timezone=True), server_default=func.now(), nullable=False),
    Column('updated_at', DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False),
)

# Projects table
projects = Table(
    'projects', metadata,
    Column('id', UUID(), primary_key=True),
    Column('name', String(255), nullable=False),
    Column('description', Text()),
    Column('category', Enum(project_category_enum), nullable=False),
    Column('evaluation_objectives', Text()),
    Column('owner_id', UUID(), ForeignKey('users.id'), nullable=False),
    Column('start_date', DateTime(timezone=True), nullable=True),
    Column('end_date', DateTime(timezone=True), nullable=True),
    Column('status', Enum(project_status_enum), server_default='active', nullable=False),
    Column('created_at', DateTime(timezone=True), server_default=func.now(), nullable=False),
    Column('updated_at', DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False),
)

# Datasets table
datasets = Table(
    'datasets', metadata,
    Column('id', UUID(), primary_key=True),
    Column('name', String(255), nullable=False),
    Column('description', Text()),
    Column('file_path', String(500), nullable=False),
    Column('file_type', String(10), nullable=False),
    Column('status', Enum(dataset_status_enum), server_default='uploading', nullable=False),
    Column('import_status', Enum(import_status_enum), server_default='pending', nullable=False),
    Column('row_count', Integer, nullable=True, server_default='0'),
    Column('valid_records', Integer, nullable=True, server_default='0'),
    Column('invalid_records', Integer, nullable=True, server_default='0'),
    Column('error_details', Text()),
    Column('owner_id', UUID(), ForeignKey('users.id'), nullable=False),
    Column('created_at', DateTime(timezone=True), server_default=func.now(), nullable=False),
    Column('updated_at', DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False),
)

# Test cases table
test_cases = Table(
    'test_cases', metadata,
    Column('id', UUID(), primary_key=True),
    Column('project_id', UUID(), ForeignKey('projects.id'), nullable=False),
    Column('dataset_id', UUID(), ForeignKey('datasets.id'), nullable=True),
    Column('prompt', Text(), nullable=False),
    Column('expected_answer', Text()),
    Column('reference_context', Text()),
    Column('evaluation_category', Enum(project_category_enum), nullable=True),
    Column('difficulty_level', String(100), server_default='medium', nullable=True),
    Column('metadata', JSON, nullable=True, server_default='{}'),
    Column('source_dataset', String(255)),
    Column('status', Enum(test_case_status_enum), server_default='pending', nullable=False),
    Column('created_at', DateTime(timezone=True), server_default=func.now(), nullable=False),
    Column('updated_at', DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False),
)

# Define indexes separately after table creation
# We'll add them after

# Models table
models = Table(
    'models', metadata,
    Column('id', UUID(), primary_key=True),
    Column('name', String(255), nullable=False),
    Column('provider', String(255), nullable=False),
    Column('model_identifier', String(255), nullable=False),
    Column('version', String(100)),
    Column('category', Enum(model_category_enum), nullable=False),
    Column('description', Text()),
    Column('configuration_metadata', JSON, nullable=True, server_default='{}'),
    Column('status', Enum(model_status_enum), server_default='active', nullable=False),
    Column('owner_id', UUID(), ForeignKey('users.id'), nullable=False),
    Column('created_at', DateTime(timezone=True), server_default=func.now(), nullable=False),
    Column('updated_at', DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False),
)

# Model responses table
model_responses = Table(
    'model_responses', metadata,
    Column('id', UUID(), primary_key=True),
    Column('test_case_id', UUID(), ForeignKey('test_cases.id'), nullable=False),
    Column('model_id', UUID(), ForeignKey('models.id'), nullable=False),
    Column('response_text', Text(), nullable=False),
    Column('tokens_used', Integer),
    Column('cost_estimate', Float),
    Column('response_metadata', JSON, nullable=True, server_default='{}'),
    Column('status', Enum(model_status_enum), server_default='pending', nullable=False),
    Column('created_at', DateTime(timezone=True), server_default=func.now(), nullable=False),
    Column('updated_at', DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False),
)

# Evaluation criteria table
evaluation_criteria = Table(
    'evaluation_criteria', metadata,
    Column('id', UUID(), primary_key=True),
    Column('name', String(255), nullable=False),
    Column('description'),
    Column('criterion_type', Enum(criterion_type_enum), server_default='numeric', nullable=False),
    Column('min_score', Integer, server_default='1', nullable=False),
    Column('max_score', Integer, server_default='10', nullable=False),
    Column('weight', Float, server_default='1.0', nullable=False),
    Column('is_mandatory', Boolean, server_default='true', nullable=False),
    Column('guidelines'),
    Column('created_at', DateTime(timezone=True), server_default=func.now(), nullable=False),
    Column('updated_at', DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False),
)

# Evaluation runs table
evaluation_runs = Table(
    'evaluation_runs', metadata,
    Column('id', UUID(), primary_key=True),
    Column('project_id', UUID(), ForeignKey('projects.id'), nullable=False),
    Column('model_response_id', UUID(), ForeignKey('model_responses.id'), nullable=True),
    Column('name', String(255), nullable=False),
    Column('description'),
    Column('status', Enum(evaluation_run_status_enum), server_default='pending', nullable=False),
    Column('overall_weighted_score', Float),
    Column('total_criteria_evaluated', Integer, server_default='0', nullable=True),
    Column('total_scores', Integer, server_default='0', nullable=True),
    Column('annotator_id', UUID(), ForeignKey('users.id'), nullable=True),
    Column('config_metadata', JSON, nullable=True, server_default='{}'),
    Column('started_at', DateTime(timezone=True), nullable=True),
    Column('completed_at', DateTime(timezone=True), nullable=True),
    Column('created_at', DateTime(timezone=True), server_default=func.now(), nullable=False),
)

# Evaluation scores table
evaluation_scores = Table(
    'evaluation_scores', metadata,
    Column('id', UUID(), primary_key=True),
    Column('evaluation_run_id', UUID(), ForeignKey('evaluation_runs.id'), nullable=False),
    Column('criterion_id', UUID(), ForeignKey('evaluation_criteria.id'), nullable=False),
    Column('model_response_id', UUID(), ForeignKey('model_responses.id'), nullable=False),
    Column('annotator_id', UUID(), ForeignKey('users.id'), nullable=True),
    Column('score', Integer, nullable=False),
    Column('feedback'),
    Column('created_at', DateTime(timezone=True), server_default=func.now(), nullable=False),
)

# Annotations table
annotations = Table(
    'annotations', metadata,
    Column('id', UUID(), primary_key=True),
    Column('evaluation_run_id', UUID(), ForeignKey('evaluation_runs.id'), nullable=True),
    Column('project_id', UUID(), ForeignKey('projects.id'), nullable=False),
    Column('test_case_id', UUID(), ForeignKey('test_cases.id'), nullable=False),
    Column('annotator_id', UUID(), ForeignKey('users.id'), nullable=False),
    Column('model_response_id', UUID(), ForeignKey('model_responses.id'), nullable=True),
    Column('status', Enum(annotation_status_enum), server_default='pending', nullable=False),
    Column('annotation_type', Enum(annotation_type_enum), server_default='full', nullable=False),
    Column('overall_score'),
    Column('comments'),
    Column('hallucination_flags', JSON, nullable=True, server_default='{}'),
    Column('annotated_at', DateTime(timezone=True), server_default=func.now(), nullable=False),
    Column('submitted_at', DateTime(timezone=True), nullable=True),
    Column('approved_at', DateTime(timezone=True), nullable=True),
)

# Hallucination findings table
hallucination_findings = Table(
    'hallucination_findings', metadata,
    Column('id', UUID(), primary_key=True),
    Column('model_response_id', UUID(), ForeignKey('model_responses.id'), nullable=False),
    Column('annotation_id', UUID(), ForeignKey('annotations.id'), nullable=True),
    Column('hallucination_type', Enum(hallucination_type_enum), nullable=False),
    Column('claim_text', Text(), nullable=False),
    Column('evidence_text'),
    Column('reference_material'),
    Column('severity', String(100)),
    Column('annotator_id', UUID(), ForeignKey('users.id'), nullable=True),
    Column('status', String(50), server_default='flagged', nullable=False),
    Column('created_at', DateTime(timezone=True), server_default=func.now(), nullable=False),
    Column('reviewed_at', DateTime(timezone=True), nullable=True),
)

# Audit logs table
audit_logs = Table(
    'audit_logs', metadata,
    Column('id', UUID(), primary_key=True),
    Column('user_id', UUID(), ForeignKey('users.id'), nullable=False),
    Column('action', Enum(audit_action_enum), nullable=False),
    Column('target_type', String(100)),
    Column('target_id', UUID()),
    Column('details', JSON, nullable=True, server_default='{}'),
    Column('ip_address', String(45)),
    Column('user_agent', String(500)),
    Column('created_at', DateTime(timezone=True), server_default=func.now(), nullable=False),
)

# Create all tables
engine = create_engine("sqlite:///modelpulse_direct.db", echo=True)
print("Creating tables...")
metadata.create_all(engine)
print('Tables created!')

# Verify
with engine.connect() as conn:
    result = conn.execute(text("SELECT name FROM sqlite_master WHERE type='table'"))
    tables = result.fetchall()
    print(f'Tables: {[t[0] for t in tables]}')

engine.dispose()

# Clean up
if os.path.exists('modelpulse_direct.db'):
    os.remove('modelpulse_direct.db')