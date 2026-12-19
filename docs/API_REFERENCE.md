# Elucidate API Reference

Backend URL: http://127.0.0.1:8000

Frontend environment variable:
VITE_API_BASE_URL=http://127.0.0.1:8000

Interactive documentation:
http://127.0.0.1:8000/docs

Complete request schemas: openapi.json

## GET /campaigns

List Campaigns

Request body:
```json
{}
```

Response definitions:
```json
{
  "200": {
    "description": "Successful Response",
    "content": {
      "application/json": {
        "schema": {
          "items": {
            "$ref": "#/components/schemas/CampaignResponse"
          },
          "type": "array",
          "title": "Response List Campaigns Campaigns Get"
        }
      }
    }
  }
}
```

## POST /campaigns

Create Campaign

Request body:
```json
{
  "content": {
    "application/json": {
      "schema": {
        "$ref": "#/components/schemas/CampaignCreate"
      }
    }
  },
  "required": true
}
```

Response definitions:
```json
{
  "201": {
    "description": "Successful Response",
    "content": {
      "application/json": {
        "schema": {
          "$ref": "#/components/schemas/CampaignResponse"
        }
      }
    }
  },
  "422": {
    "description": "Validation Error",
    "content": {
      "application/json": {
        "schema": {
          "$ref": "#/components/schemas/HTTPValidationError"
        }
      }
    }
  }
}
```

## GET /campaigns/{campaign_id}

Get Campaign

Request body:
```json
{}
```

Response definitions:
```json
{
  "200": {
    "description": "Successful Response",
    "content": {
      "application/json": {
        "schema": {
          "$ref": "#/components/schemas/CampaignResponse"
        }
      }
    }
  },
  "422": {
    "description": "Validation Error",
    "content": {
      "application/json": {
        "schema": {
          "$ref": "#/components/schemas/HTTPValidationError"
        }
      }
    }
  }
}
```

## POST /campaigns/{campaign_id}/analyze-jd

Analyze Jd

Request body:
```json
{}
```

Response definitions:
```json
{
  "200": {
    "description": "Successful Response",
    "content": {
      "application/json": {
        "schema": {
          "$ref": "#/components/schemas/JDAnalysis"
        }
      }
    }
  },
  "422": {
    "description": "Validation Error",
    "content": {
      "application/json": {
        "schema": {
          "$ref": "#/components/schemas/HTTPValidationError"
        }
      }
    }
  }
}
```

## GET /campaigns/{campaign_id}/criteria

Get Criteria

Request body:
```json
{}
```

Response definitions:
```json
{
  "200": {
    "description": "Successful Response",
    "content": {
      "application/json": {
        "schema": {
          "type": "array",
          "items": {
            "$ref": "#/components/schemas/CriterionResponse"
          },
          "title": "Response Get Criteria Campaigns  Campaign Id  Criteria Get"
        }
      }
    }
  },
  "422": {
    "description": "Validation Error",
    "content": {
      "application/json": {
        "schema": {
          "$ref": "#/components/schemas/HTTPValidationError"
        }
      }
    }
  }
}
```

## PUT /campaigns/{campaign_id}/criteria

Approve Criteria

Request body:
```json
{
  "required": true,
  "content": {
    "application/json": {
      "schema": {
        "$ref": "#/components/schemas/CriteriaApproval"
      }
    }
  }
}
```

Response definitions:
```json
{
  "200": {
    "description": "Successful Response",
    "content": {
      "application/json": {
        "schema": {
          "type": "array",
          "items": {
            "$ref": "#/components/schemas/CriterionResponse"
          },
          "title": "Response Approve Criteria Campaigns  Campaign Id  Criteria Put"
        }
      }
    }
  },
  "422": {
    "description": "Validation Error",
    "content": {
      "application/json": {
        "schema": {
          "$ref": "#/components/schemas/HTTPValidationError"
        }
      }
    }
  }
}
```

## GET /

Root

Request body:
```json
{}
```

Response definitions:
```json
{
  "200": {
    "description": "Successful Response",
    "content": {
      "application/json": {
        "schema": {}
      }
    }
  }
}
```

## GET /health

Health Check

Request body:
```json
{}
```

Response definitions:
```json
{
  "200": {
    "description": "Successful Response",
    "content": {
      "application/json": {
        "schema": {}
      }
    }
  }
}
```

## POST /campaigns/{campaign_id}/resumes

Upload Resumes

Request body:
```json
{
  "required": true,
  "content": {
    "multipart/form-data": {
      "schema": {
        "$ref": "#/components/schemas/Body_upload_resumes_campaigns__campaign_id__resumes_post"
      }
    }
  }
}
```

Response definitions:
```json
{
  "200": {
    "description": "Successful Response",
    "content": {
      "application/json": {
        "schema": {}
      }
    }
  },
  "422": {
    "description": "Validation Error",
    "content": {
      "application/json": {
        "schema": {
          "$ref": "#/components/schemas/HTTPValidationError"
        }
      }
    }
  }
}
```

## GET /campaigns/{campaign_id}/candidates

List Candidates

Request body:
```json
{}
```

Response definitions:
```json
{
  "200": {
    "description": "Successful Response",
    "content": {
      "application/json": {
        "schema": {}
      }
    }
  },
  "422": {
    "description": "Validation Error",
    "content": {
      "application/json": {
        "schema": {
          "$ref": "#/components/schemas/HTTPValidationError"
        }
      }
    }
  }
}
```

## POST /campaigns/{campaign_id}/intake

Upload Candidate Intake

Request body:
```json
{
  "required": true,
  "content": {
    "multipart/form-data": {
      "schema": {
        "$ref": "#/components/schemas/Body_upload_candidate_intake_campaigns__campaign_id__intake_post"
      }
    }
  }
}
```

Response definitions:
```json
{
  "200": {
    "description": "Successful Response",
    "content": {
      "application/json": {
        "schema": {}
      }
    }
  },
  "422": {
    "description": "Validation Error",
    "content": {
      "application/json": {
        "schema": {
          "$ref": "#/components/schemas/HTTPValidationError"
        }
      }
    }
  }
}
```

## PATCH /campaigns/{campaign_id}/candidates/{candidate_id}/intake

Update Candidate Intake

Request body:
```json
{
  "required": true,
  "content": {
    "application/json": {
      "schema": {
        "$ref": "#/components/schemas/CandidateIntakeUpdate"
      }
    }
  }
}
```

Response definitions:
```json
{
  "200": {
    "description": "Successful Response",
    "content": {
      "application/json": {
        "schema": {}
      }
    }
  },
  "422": {
    "description": "Validation Error",
    "content": {
      "application/json": {
        "schema": {
          "$ref": "#/components/schemas/HTTPValidationError"
        }
      }
    }
  }
}
```

## POST /campaigns/{campaign_id}/analyze

Analyze Campaign

Request body:
```json
{}
```

Response definitions:
```json
{
  "202": {
    "description": "Successful Response",
    "content": {
      "application/json": {
        "schema": {}
      }
    }
  },
  "422": {
    "description": "Validation Error",
    "content": {
      "application/json": {
        "schema": {
          "$ref": "#/components/schemas/HTTPValidationError"
        }
      }
    }
  }
}
```

## GET /campaigns/{campaign_id}/status

Analysis Status

Request body:
```json
{}
```

Response definitions:
```json
{
  "200": {
    "description": "Successful Response",
    "content": {
      "application/json": {
        "schema": {}
      }
    }
  },
  "422": {
    "description": "Validation Error",
    "content": {
      "application/json": {
        "schema": {
          "$ref": "#/components/schemas/HTTPValidationError"
        }
      }
    }
  }
}
```

## GET /campaigns/{campaign_id}/recommendations

Candidate Recommendations

Request body:
```json
{}
```

Response definitions:
```json
{
  "200": {
    "description": "Successful Response",
    "content": {
      "application/json": {
        "schema": {}
      }
    }
  },
  "422": {
    "description": "Validation Error",
    "content": {
      "application/json": {
        "schema": {
          "$ref": "#/components/schemas/HTTPValidationError"
        }
      }
    }
  }
}
```

## GET /campaigns/{campaign_id}/candidates/{candidate_id}/evaluation

Candidate Evaluation

Request body:
```json
{}
```

Response definitions:
```json
{
  "200": {
    "description": "Successful Response",
    "content": {
      "application/json": {
        "schema": {}
      }
    }
  },
  "422": {
    "description": "Validation Error",
    "content": {
      "application/json": {
        "schema": {
          "$ref": "#/components/schemas/HTTPValidationError"
        }
      }
    }
  }
}
```

## GET /campaigns/{campaign_id}/feasibility

Campaign Feasibility

Request body:
```json
{}
```

Response definitions:
```json
{
  "200": {
    "description": "Successful Response",
    "content": {
      "application/json": {
        "schema": {}
      }
    }
  },
  "422": {
    "description": "Validation Error",
    "content": {
      "application/json": {
        "schema": {
          "$ref": "#/components/schemas/HTTPValidationError"
        }
      }
    }
  }
}
```

## POST /campaigns/{campaign_id}/simulate

Simulate Campaign

Request body:
```json
{
  "required": true,
  "content": {
    "application/json": {
      "schema": {
        "$ref": "#/components/schemas/SimulationRequest"
      }
    }
  }
}
```

Response definitions:
```json
{
  "200": {
    "description": "Successful Response",
    "content": {
      "application/json": {
        "schema": {}
      }
    }
  },
  "422": {
    "description": "Validation Error",
    "content": {
      "application/json": {
        "schema": {
          "$ref": "#/components/schemas/HTTPValidationError"
        }
      }
    }
  }
}
```

## GET /campaigns/{campaign_id}/simulations

List Simulations

Request body:
```json
{}
```

Response definitions:
```json
{
  "200": {
    "description": "Successful Response",
    "content": {
      "application/json": {
        "schema": {}
      }
    }
  },
  "422": {
    "description": "Validation Error",
    "content": {
      "application/json": {
        "schema": {
          "$ref": "#/components/schemas/HTTPValidationError"
        }
      }
    }
  }
}
```

## GET /campaigns/{campaign_id}/brief

Manager Brief

Request body:
```json
{}
```

Response definitions:
```json
{
  "200": {
    "description": "Successful Response",
    "content": {
      "application/json": {
        "schema": {}
      }
    }
  },
  "422": {
    "description": "Validation Error",
    "content": {
      "application/json": {
        "schema": {
          "$ref": "#/components/schemas/HTTPValidationError"
        }
      }
    }
  }
}
```

## GET /campaigns/{campaign_id}/platforms

Platform Recommendations

Request body:
```json
{}
```

Response definitions:
```json
{
  "200": {
    "description": "Successful Response",
    "content": {
      "application/json": {
        "schema": {}
      }
    }
  },
  "422": {
    "description": "Validation Error",
    "content": {
      "application/json": {
        "schema": {
          "$ref": "#/components/schemas/HTTPValidationError"
        }
      }
    }
  }
}
```

## POST /campaigns/{campaign_id}/job-post

Generate Job Post

Request body:
```json
{
  "required": true,
  "content": {
    "application/json": {
      "schema": {
        "$ref": "#/components/schemas/JobPostRequest"
      }
    }
  }
}
```

Response definitions:
```json
{
  "200": {
    "description": "Successful Response",
    "content": {
      "application/json": {
        "schema": {}
      }
    }
  },
  "422": {
    "description": "Validation Error",
    "content": {
      "application/json": {
        "schema": {
          "$ref": "#/components/schemas/HTTPValidationError"
        }
      }
    }
  }
}
```

## GET /campaigns/{campaign_id}/job-post

Get Job Post

Request body:
```json
{}
```

Response definitions:
```json
{
  "200": {
    "description": "Successful Response",
    "content": {
      "application/json": {
        "schema": {}
      }
    }
  },
  "422": {
    "description": "Validation Error",
    "content": {
      "application/json": {
        "schema": {
          "$ref": "#/components/schemas/HTTPValidationError"
        }
      }
    }
  }
}
```
