"""
TerraSpectra 1D-Convolutional Neural Network (1D-CNN) Module
Author: Shravani (Machine Learning Specialist)
Description: PyTorch 1D-CNN architecture designed specifically for continuous
180-band hyperspectral reflectance signatures with local receptive fields.
"""

import os
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import TensorDataset, DataLoader
import numpy as np
from sklearn.base import BaseEstimator, ClassifierMixin
from typing import Dict, Any, Optional

class Spectral1DCNN(nn.Module):
    """
    1D-CNN tailored for spectral sequence modeling.
    Extracts multi-scale local absorption features via hierarchical 1D convolutions.
    """
    def __init__(self, in_bands: int = 180, num_classes: int = 5, dropout_rate: float = 0.4):
        super(Spectral1DCNN, self).__init__()
        
        # Block 1: Captures broad absorption profiles (window ~ 7 bands = ~23 nm)
        self.conv1 = nn.Conv1d(in_channels=1, out_channels=32, kernel_size=7, stride=1, padding=3)
        self.bn1 = nn.BatchNorm1d(32)
        self.relu = nn.ReLU()
        self.pool1 = nn.MaxPool1d(kernel_size=2) # 180 -> 90
        
        # Block 2: Captures local inflection slopes (window ~ 5 bands = ~16 nm)
        self.conv2 = nn.Conv1d(in_channels=32, out_channels=64, kernel_size=5, stride=1, padding=2)
        self.bn2 = nn.BatchNorm1d(64)
        self.pool2 = nn.MaxPool1d(kernel_size=2) # 90 -> 45
        
        # Block 3: Captures fine absorption pits (window ~ 3 bands = ~10 nm)
        self.conv3 = nn.Conv1d(in_channels=64, out_channels=128, kernel_size=3, stride=1, padding=1)
        self.bn3 = nn.BatchNorm1d(128)
        self.global_pool = nn.AdaptiveAvgPool1d(1) # 45 -> 1
        
        # Classification Head
        self.flatten = nn.Flatten()
        self.dropout = nn.Dropout(dropout_rate)
        self.fc1 = nn.Linear(128, 64)
        self.fc2 = nn.Linear(64, num_classes)
        
    def forward(self, x):
        # Input shape: (Batch, 1, 180)
        x = self.pool1(self.relu(self.bn1(self.conv1(x))))
        x = self.pool2(self.relu(self.bn2(self.conv2(x))))
        x = self.global_pool(self.relu(self.bn3(self.conv3(x))))
        x = self.flatten(x)
        x = self.dropout(x)
        x = self.relu(self.fc1(x))
        out = self.fc2(x)
        return out

class PyTorch1DCNNClassifier(BaseEstimator, ClassifierMixin):
    """Scikit-Learn compatible wrapper around Spectral1DCNN."""
    
    def __init__(self, in_bands: int = 180, num_classes: int = 5, epochs: int = 60, lr: float = 0.001, batch_size: int = 32, random_state: int = 42):
        self.in_bands = in_bands
        self.num_classes = num_classes
        self.epochs = epochs
        self.lr = lr
        self.batch_size = batch_size
        self.random_state = random_state
        self.classes_ = np.arange(num_classes)
        self.model = None
        self.history_ = []
        
    def fit(self, X: np.ndarray, y: np.ndarray):
        torch.manual_seed(self.random_state)
        np.random.seed(self.random_state)
        
        self.model = Spectral1DCNN(in_bands=self.in_bands, num_classes=self.num_classes)
        self.model.train()
        
        # Compute balanced class weights for CrossEntropyLoss
        counts = np.bincount(y, minlength=self.num_classes)
        weights = len(y) / (self.num_classes * (counts + 1e-8))
        class_weights_t = torch.tensor(weights, dtype=torch.float32)
        
        criterion = nn.CrossEntropyLoss(weight=class_weights_t)
        optimizer = optim.Adam(self.model.parameters(), lr=self.lr, weight_decay=1e-4)
        
        X_t = torch.tensor(X, dtype=torch.float32).unsqueeze(1) # (N, 1, 180)
        y_t = torch.tensor(y, dtype=torch.long)
        dataset = TensorDataset(X_t, y_t)
        loader = DataLoader(dataset, batch_size=self.batch_size, shuffle=True)
        
        self.history_ = []
        for epoch in range(1, self.epochs + 1):
            epoch_loss = 0.0
            correct = 0
            total = 0
            for batch_x, batch_y in loader:
                optimizer.zero_grad()
                outputs = self.model(batch_x)
                loss = criterion(outputs, batch_y)
                loss.backward()
                optimizer.step()
                
                epoch_loss += loss.item() * len(batch_y)
                preds = outputs.argmax(dim=1)
                correct += (preds == batch_y).sum().item()
                total += len(batch_y)
                
            loss_avg = epoch_loss / total
            acc = correct / total
            self.history_.append({"epoch": epoch, "loss": loss_avg, "accuracy": acc})
            
        return self
        
    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        self.model.eval()
        X_t = torch.tensor(X, dtype=torch.float32).unsqueeze(1)
        with torch.no_grad():
            logits = self.model(X_t)
            probs = torch.softmax(logits, dim=1).numpy()
        return probs

    def predict(self, X: np.ndarray) -> np.ndarray:
        probs = self.predict_proba(X)
        return probs.argmax(axis=1)

    def save(self, filepath: str):
        os.makedirs(os.path.dirname(os.path.abspath(filepath)), exist_ok=True)
        torch.save({
            "model_state_dict": self.model.state_dict(),
            "in_bands": self.in_bands,
            "num_classes": self.num_classes,
            "history": self.history_
        }, filepath)

    @classmethod
    def load(cls, filepath: str) -> "PyTorch1DCNNClassifier":
        checkpoint = torch.load(filepath, map_location=torch.device("cpu"), weights_only=False)
        instance = cls(in_bands=checkpoint["in_bands"], num_classes=checkpoint["num_classes"])
        instance.model = Spectral1DCNN(in_bands=checkpoint["in_bands"], num_classes=checkpoint["num_classes"])
        instance.model.load_state_dict(checkpoint["model_state_dict"])
        instance.model.eval()
        instance.history_ = checkpoint.get("history", [])
        return instance
