import express from "express";
import { audit } from "./audit";
const app = express();
app.post("/transfers", audit);
