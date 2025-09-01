import torch.nn as nn
import math
import torch.utils.model_zoo as model_zoo
import torch
import numpy as np
import torch.nn.functional as F
from torchvision import models
import torchvision
from torch.utils.data import DataLoader, TensorDataset
import cv2

from emg_Online0807_lin.mmd_loss import MMDLoss
from lmmd_loss import lmmd

__all__ = ['ResNet', 'resnet18', 'resnet34', 'resnet50', 'resnet101',
           'resnet152']
device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")

resnet_dict = {
    "resnet18": models.resnet18,
    "resnet34": models.resnet34,
    "resnet50": models.resnet50,
    "resnet101": models.resnet101,
    "resnet152": models.resnet152,
}
model_urls = {
    'resnet18': 'https://download.pytorch.org/models/resnet18-5c106cde.pth',
    'resnet34': 'https://download.pytorch.org/models/resnet34-333f7ec4.pth',
    'resnet50': 'https://download.pytorch.org/models/resnet50-19c8e357.pth',
    'resnet101': 'https://download.pytorch.org/models/resnet101-5d3b4d8f.pth',
    'resnet152': 'https://download.pytorch.org/models/resnet152-b121ed2d.pth',
}


cuda = torch.cuda.is_available()
kwargs = {'num_workers': 0, 'pin_memory': True} if cuda else {}


def interpolation(data, interpshape):
    m = data.shape[0]
    data_interpolation = np.zeros((m, interpshape, interpshape))
    for i in range(m):
        data_interpolation[i] = cv2.resize(data[i], (interpshape, interpshape), interpolation=cv2.INTER_CUBIC)
    return data_interpolation


def get_dataloader(data, label, batch_size=10, interpshape=112, shuffle=True, drop_last=False):
    data = interpolation(data, interpshape)  # interpolate the feature images
    data = np.stack((data,) * 3, 1)
    # 创建dataset对象
    data_set = TensorDataset(torch.tensor(data, dtype=torch.float), torch.tensor(label, dtype=torch.float))
    # 创建dataloader对象
    data_loader = DataLoader(dataset=data_set, batch_size=batch_size, shuffle=shuffle, drop_last=drop_last, **kwargs)
    return data_loader


# def get_dataloader(data, label, batch_size=10, interpshape=112, shuffle=True, drop_last=False):
#     data0 = interpolation(data[:, :, :, 0], interpshape)  # interpolate the feature images
#     data1 = interpolation(data[:, :, :, 1], interpshape)  # interpolate the feature images
#     data2 = interpolation(data[:, :, :, 2], interpshape)  # interpolate the feature images
#     data = np.stack([data0, data1, data2], 3)
#     data = np.transpose(data, [0, 3, 1, 2])
#     # data = np.stack((data,) * 3, 1)
#     # 创建dataset对象
#     data_set = TensorDataset(torch.tensor(data, dtype=torch.float), torch.tensor(label, dtype=torch.float))
#     # 创建dataloader对象
#     data_loader = DataLoader(dataset=data_set, batch_size=batch_size, shuffle=shuffle, drop_last=drop_last, **kwargs)
#     return data_loader


def conv3x3(in_planes, out_planes, stride=1):
    """3x3 convolution with padding"""
    return nn.Conv2d(in_planes, out_planes, kernel_size=3, stride=stride,
                     padding=1, bias=False)


class BasicBlock(nn.Module):
    expansion = 1

    def __init__(self, inplanes, planes, stride=1, downsample=None):
        super(BasicBlock, self).__init__()
        self.conv1 = conv3x3(inplanes, planes, stride)
        self.bn1 = nn.BatchNorm2d(planes)
        self.relu = nn.ReLU(inplace=True)
        self.conv2 = conv3x3(planes, planes)
        self.bn2 = nn.BatchNorm2d(planes)
        self.downsample = downsample
        self.stride = stride

    def forward(self, x):
        residual = x

        out = self.conv1(x)
        out = self.bn1(out)
        out = self.relu(out)

        out = self.conv2(out)
        out = self.bn2(out)

        if self.downsample is not None:
            residual = self.downsample(x)

        out += residual
        out = self.relu(out)

        return out


class Bottleneck(nn.Module):
    expansion = 4

    def __init__(self, inplanes, planes, stride=1, downsample=None):
        super(Bottleneck, self).__init__()
        self.conv1 = nn.Conv2d(inplanes, planes, kernel_size=1, bias=False)
        self.bn1 = nn.BatchNorm2d(planes)
        self.conv2 = nn.Conv2d(planes, planes, kernel_size=3, stride=stride,
                               padding=1, bias=False)
        self.bn2 = nn.BatchNorm2d(planes)
        self.conv3 = nn.Conv2d(planes, planes * 4, kernel_size=1, bias=False)
        self.bn3 = nn.BatchNorm2d(planes * 4)
        self.relu = nn.ReLU(inplace=True)
        self.downsample = downsample
        self.stride = stride

    def forward(self, x):
        residual = x

        out = self.conv1(x)
        out = self.bn1(out)
        out = self.relu(out)

        out = self.conv2(out)
        out = self.bn2(out)
        out = self.relu(out)

        out = self.conv3(out)
        out = self.bn3(out)

        if self.downsample is not None:
            residual = self.downsample(x)

        out += residual
        out = self.relu(out)

        return out


class ResNet(nn.Module):

    def __init__(self, block, layers, num_classes=1000):
        self.inplanes = 64
        super(ResNet, self).__init__()
        self.conv1 = nn.Conv2d(3, 64, kernel_size=7, stride=2, padding=3,
                               bias=False)  # kernel_size=7
        self.bn1 = nn.BatchNorm2d(64)
        self.relu = nn.ReLU(inplace=True)
        self.maxpool = nn.MaxPool2d(kernel_size=3, stride=2, padding=1)
        self.layer1 = self._make_layer(block, 64, layers[0])
        self.layer2 = self._make_layer(block, 128, layers[1], stride=2)
        self.layer3 = self._make_layer(block, 256, layers[2], stride=2)
        self.layer4 = self._make_layer(block, 512, layers[3], stride=2)
        # self.avgpool = nn.AvgPool2d(1, stride=1)  # 原本是7
        self.avgpool = nn.AdaptiveAvgPool2d((1, 1))
        self.baselayer = [self.conv1, self.bn1, self.layer1, self.layer2, self.layer3, self.layer4]
        self.fc = nn.Linear(512 * block.expansion, num_classes)

        for m in self.modules():
            if isinstance(m, nn.Conv2d):
                n = m.kernel_size[0] * m.kernel_size[1] * m.out_channels
                m.weight.data.normal_(0, math.sqrt(2. / n))
            elif isinstance(m, nn.BatchNorm2d):
                m.weight.data.fill_(1)
                m.bias.data.zero_()

    def _make_layer(self, block, planes, blocks, stride=1):
        downsample = None
        if stride != 1 or self.inplanes != planes * block.expansion:
            downsample = nn.Sequential(
                nn.Conv2d(self.inplanes, planes * block.expansion,
                          kernel_size=1, stride=stride, bias=False),
                nn.BatchNorm2d(planes * block.expansion),
            )  # kernel_size=1

        layers = []
        layers.append(block(self.inplanes, planes, stride, downsample))
        self.inplanes = planes * block.expansion
        for i in range(1, blocks):
            layers.append(block(self.inplanes, planes))

        return nn.Sequential(*layers)

    def forward(self, x):
        x = self.conv1(x)
        x = self.bn1(x)
        x = self.relu(x)
        x = self.maxpool(x)

        x = self.layer1(x)
        x = self.layer2(x)
        x = self.layer3(x)
        x = self.layer4(x)
        x = self.avgpool(x)
        x = x.view(x.size(0), -1)

        return x


class DSDAN_xllin(nn.Module):
    def __init__(self, num_classes=6, pretrained=True):
        super(DSDAN_xllin, self).__init__()
        self.resnet_layers = nn.Sequential(*list(resnet18(pretrained).children())[:-5])
        self.avgpool = nn.AdaptiveAvgPool2d((1, 1))

        self.fc_cls = nn.Linear(64, num_classes)

    def forward(self, source, teacher=False):
        source = self.resnet_layers(source)
        source = self.avgpool(source)
        source = source.view(source.size(0), -1)

        if teacher:
            s_pred = self.fc_cls2(source)
        else:
            s_pred = self.fc_cls1(source)

        return s_pred, source


class DSAN(nn.Module):
    def __init__(self, num_classes=7, pretrained=True):
        super(DSAN, self).__init__()
        self.resnet_layers = nn.Sequential(*list(resnet18(pretrained).children())[:-5])
        self.avgpool = nn.AdaptiveAvgPool2d((1, 1))
        self.fc = nn.Linear(64, num_classes)
        self.criterion = nn.CrossEntropyLoss()
        self.optimizer = torch.optim.AdamW(self.parameters(), lr=0.0001, weight_decay=1e-4)
        self.scheduler = torch.optim.lr_scheduler.MultiStepLR(self.optimizer, milestones=[5, 15])

    def forward(self, x):
        x = self.resnet_layers(x)
        x = self.avgpool(x)
        x = x.view(x.size(0), -1)
        s_pred = self.fc(x)
        return s_pred, x

    def fit(self, data, label):
        labeled_dataloader = get_dataloader(data, label.reshape(-1), batch_size=32, interpshape=112, shuffle=True, drop_last=False)
        epoches = 20
        self.train()
        for epoch in range(epoches):
            print('epoch:', epoch)
            iter_source = iter(labeled_dataloader)
            for i in range(len(labeled_dataloader)):
                labeled_imgs, labels = next(iter_source)
                labeled_imgs, labels = labeled_imgs.to(device), labels.to(device).long()

                self.optimizer.zero_grad()
                out, _ = self.forward(labeled_imgs)
                loss_cls = self.criterion(out, labels)
                loss_b = torch.sum(F.softmax(out, dim=1).mean(dim=0) * torch.log(F.softmax(out, dim=1).mean(dim=0)))
                loss_c = self.criterion(out, labels)
                loss = loss_cls + loss_b + loss_c
                loss.backward()
                self.optimizer.step()
            self.scheduler.step()

    def adapt(self, labeled_dataloader, testing_samples):  # 输入老用户数据，和用于更新网络的测试数据
        print('target samples:', testing_samples.shape)
        data_set = TensorDataset(testing_samples)
        # 创建dataloader对象
        unlabeled_dataloader = DataLoader(dataset=data_set, batch_size=32, shuffle=True, drop_last=False, **kwargs)
        iters = 0
        mmd = MMDLoss()
        epoches = 20
        self.train()
        for epoch in range(epoches):
            print('epoch:', epoch)
            # generate pse_labels with teacher model
            iter_cali = iter(labeled_dataloader)
            iter_target = iter(unlabeled_dataloader)
            iter_num = max(len(labeled_dataloader), len(unlabeled_dataloader))
            print('adapting for epoch:{}'.format(epoch))

            for i in range(iter_num):
                if i % len(labeled_dataloader) == 0:
                    iter_cali = iter(labeled_dataloader)
                if i % len(unlabeled_dataloader) == 0:
                    iter_target = iter(unlabeled_dataloader)
                data_cali, label_cali = next(iter_cali)
                data_target = next(iter_target)[0]

                if cuda:
                    data_cali, label_cali = data_cali.to(device), label_cali.to(device).long()
                    data_target = data_target.to(device)
                self.optimizer.zero_grad()
                label_feature_pred1, s_features = self.forward(data_cali)
                loss_cls1 = self.criterion(label_feature_pred1, label_cali)
                label_target_pred1, t_features = self.forward(data_target)
                loss_lmmd = lmmd(s_features, t_features, label_cali.long(), F.softmax(label_target_pred1, dim=1), class_num=5)
                # loss_mmd = mmd(s_features, t_features)
                loss_b = torch.sum(F.softmax(label_feature_pred1, dim=1).mean(dim=0) * torch.log(F.softmax(label_feature_pred1, dim=1).mean(dim=0)))
                loss_c = self.criterion(label_feature_pred1, label_cali)
                loss = loss_cls1 + 0.1 * loss_lmmd + loss_b + loss_c
                loss.backward()
                self.optimizer.step()
                iters += 1
                if iters % 100 == 0:
                    print('adaptation epoches:{}, iter:{}, loss:{:.4f}'.format(epoch, iters, loss.item()))
            self.scheduler.step()

    def predict(self, data):
        probs = self.predict_prob(data)
        predictions = probs.data.max(1)[1]
        return predictions

    def predict_prob(self, data):
        logits, _ = self.forward(data)
        probs = F.softmax(logits, dim=1)
        return probs

    def test_model(self, x_test, y_test):
        test_dataloader = get_dataloader(x_test, y_test.reshape(-1), batch_size=32, interpshape=112, shuffle=False,
                                            drop_last=False)
        self.eval()
        total_acc = 0
        total_loss = 0
        with torch.no_grad():
            for data in test_dataloader:
                labeled_imgs, labels = data
                # labeled_imgs, labels = labeled_imgs.cuda(), labels.cuda().long()
                labeled_imgs, labels = labeled_imgs.to(device), labels.to(device).long()

                out, _ = self.forward(labeled_imgs)
                loss = self.criterion(out, labels)
                acc = (torch.argmax(out, 1) == labels).sum()
                total_acc += acc.item()
                total_loss += loss.item()
        print(' Test ACC: ', total_acc / len(y_test))
        print(' Test LOSS: ', total_loss)


class CNN(nn.Module):
    def __init__(self, num_classes=7, pretrained=True):
        super(CNN, self).__init__()
        self.resnet_layers = nn.Sequential(*list(resnet18(pretrained).children())[:-5])
        self.avgpool = nn.AdaptiveAvgPool2d((1, 1))
        self.fc = nn.Linear(64, num_classes)
        self.criterion = nn.CrossEntropyLoss()
        self.optimizer = torch.optim.AdamW(self.parameters(), lr=0.0001, weight_decay=1e-4)
        self.scheduler = torch.optim.lr_scheduler.MultiStepLR(self.optimizer, milestones=[5, 15])

    def forward(self, x):
        x = self.resnet_layers(x)
        x = self.avgpool(x)
        x = x.view(x.size(0), -1)
        s_pred = self.fc(x)
        return s_pred, x

    def fit(self, data, label):
        labeled_dataloader = get_dataloader(data, label.reshape(-1), batch_size=32, interpshape=112, shuffle=True, drop_last=False)
        epoches = 20
        self.train()
        for epoch in range(epoches):
            print('epoch:', epoch)
            iter_source = iter(labeled_dataloader)
            for i in range(len(labeled_dataloader)):
                labeled_imgs, labels = next(iter_source)
                labeled_imgs, labels = labeled_imgs.to(device), labels.to(device).long()

                self.optimizer.zero_grad()
                out, _ = self.forward(labeled_imgs)
                loss = self.criterion(out, labels)
                loss.backward()
                self.optimizer.step()
            self.scheduler.step()

    def predict(self, data):
        probs = self.predict_prob(data)
        predictions = probs.data.max(1)[1]
        return predictions

    def predict_prob(self, data):
        logits, _ = self.forward(data)
        probs = F.softmax(logits, dim=1)
        return probs

    def test_model(self, x_test, y_test):
        test_dataloader = get_dataloader(x_test, y_test.reshape(-1), batch_size=32, interpshape=112, shuffle=False,
                                            drop_last=False)
        iter_test = iter(test_dataloader)
        self.eval()
        total_acc = 0
        total_loss = 0
        with torch.no_grad():
            for data in test_dataloader:
                labeled_imgs, labels = data
                # labeled_imgs, labels = labeled_imgs.cuda(), labels.cuda().long()
                labeled_imgs, labels = labeled_imgs.to(device), labels.to(device).long()

                out, _ = self.forward(labeled_imgs)
                loss = self.criterion(out, labels)
                acc = (torch.argmax(out, 1) == labels).sum()
                total_acc += acc.item()
                total_loss += loss.item()
        print(' Test ACC: ', total_acc / len(y_test))
        print(' Test LOSS: ', total_loss)


class DSDAN(nn.Module):
    def __init__(self, num_classes=7, pretrained=True):
        super(DSDAN, self).__init__()
        self.resnet_layers = nn.Sequential(*list(resnet18(pretrained).children())[:-5])
        self.avgpool = nn.AdaptiveAvgPool2d((1, 1))
        self.fc = nn.Linear(64, num_classes)
        self.fc2 = nn.Linear(64, num_classes)
        self.criterion = nn.CrossEntropyLoss()
        self.optimizer = torch.optim.AdamW(self.parameters(), lr=0.0001, weight_decay=1e-4)
        self.scheduler = torch.optim.lr_scheduler.MultiStepLR(self.optimizer, milestones=[5, 15])

    def forward(self, x, student=False):
        x = self.resnet_layers(x)
        x = self.avgpool(x)
        x = x.view(x.size(0), -1)
        if student:
            s_pred = self.fc2(x)
        else:
            s_pred = self.fc(x)
        return s_pred, x

    def fit(self, data, label):
        labeled_dataloader = get_dataloader(data, label.reshape(-1), batch_size=32, interpshape=112, shuffle=True, drop_last=False)
        epoches = 20
        self.train()
        for epoch in range(epoches):
            print('epoch:', epoch)
            iter_source = iter(labeled_dataloader)
            for i in range(len(labeled_dataloader)):
                labeled_imgs, labels = next(iter_source)
                labeled_imgs, labels = labeled_imgs.to(device), labels.to(device).long()

                self.optimizer.zero_grad()
                out, _ = self.forward(labeled_imgs)
                loss_cls = self.criterion(out, labels)
                loss_b = torch.sum(F.softmax(out, dim=1).mean(dim=0) * torch.log(F.softmax(out, dim=1).mean(dim=0)))
                loss_c = self.criterion(out, labels)
                loss = loss_cls + loss_b + loss_c
                loss.backward()
                self.optimizer.step()
            self.scheduler.step()

    def adapt(self, labeled_dataloader, testing_samples):  # 输入老用户数据，和用于更新网络的测试数据
        print('target samples:', testing_samples.shape)
        data_set = TensorDataset(testing_samples)
        # 创建dataloader对象
        unlabeled_dataloader = DataLoader(dataset=data_set, batch_size=32, shuffle=True, drop_last=False, **kwargs)
        iters = 0
        epoches = 20
        self.train()
        for epoch in range(epoches):
            print('epoch:', epoch)
            # generate pse_labels with teacher model
            iter_cali = iter(labeled_dataloader)
            iter_target = iter(unlabeled_dataloader)
            iter_num = max(len(labeled_dataloader), len(unlabeled_dataloader))
            print('adapting for epoch:{}'.format(epoch))

            for i in range(iter_num):
                if i % len(labeled_dataloader) == 0:
                    iter_cali = iter(labeled_dataloader)
                if i % len(unlabeled_dataloader) == 0:
                    iter_target = iter(unlabeled_dataloader)
                data_cali, label_cali = next(iter_cali)
                data_target = next(iter_target)[0]

                if cuda:
                    data_cali, label_cali = data_cali.to(device), label_cali.to(device)
                    data_target = data_target.to(device)
                self.optimizer.zero_grad()
                label_feature_pred1, s_features = self.forward(data_cali)
                loss_cls1 = self.criterion(label_feature_pred1, label_cali.long())
                label_target_pred1, t_features = self.forward(data_target)
                loss_lmmd = lmmd(s_features, t_features, label_cali.long(), F.softmax(label_target_pred1, dim=1), class_num=5)
                loss = loss_cls1 + 0.1 * loss_lmmd
                loss.backward()
                self.optimizer.step()

                # generate the pseudo_label
                label_target_pseudo, _ = self.forward(data_target)
                target_pseudo = label_target_pseudo.data.max(1)[1]

                # Second Loop
                self.optimizer.zero_grad()
                label_target_pred2, _ = self.forward(data_target, student=True)
                loss_cls2_t = F.nll_loss(F.log_softmax(label_target_pred2, dim=1), target_pseudo.long())
                label_feature_pred2, _ = self.forward(data_cali, student=True)
                loss_cls2_s = F.nll_loss(F.log_softmax(label_feature_pred2, dim=1), label_cali.long())
                loss2 = loss_cls2_s + loss_cls2_t
                loss2.backward()
                self.optimizer.step()

                iters += 1
                if iters % 100 == 0:
                    print('adaptation epoches:{}, iter:{}, loss:{:.4f}'.format(epoch, iters, loss.item()))
            self.scheduler.step()

    def predict(self, data):
        probs = self.predict_prob(data)
        predictions = probs.data.max(1)[1]
        return predictions

    def predict_prob(self, data):
        logits, _ = self.forward(data)
        probs = F.softmax(logits, dim=1)
        return probs

    def test_model(self, x_test, y_test):
        test_dataloader = get_dataloader(x_test, y_test.reshape(-1), batch_size=32, interpshape=112, shuffle=False,
                                            drop_last=False)
        iter_test = iter(test_dataloader)
        self.eval()
        total_acc = 0
        total_loss = 0
        with torch.no_grad():
            for data in test_dataloader:
                labeled_imgs, labels = data
                labeled_imgs, labels = labeled_imgs.cuda(), labels.cuda().long()
                # labeled_imgs, labels = labeled_imgs.to(device), labels.to(device).long()

                out, _ = self.forward(labeled_imgs)
                loss = self.criterion(out, labels)
                acc = (torch.argmax(out, 1) == labels).sum()
                total_acc += acc.item()
                total_loss += loss.item()
        print(' Test ACC: ', total_acc / len(y_test))
        print(' Test LOSS: ', total_loss)

def resnet18(pretrained=False, **kwargs):
    """Constructs a ResNet-18 model.

    Args:
        pretrained (bool): If True, returns a model pre-trained on ImageNet
    """
    model = ResNet(BasicBlock, [2, 2, 4, 2], **kwargs)
    if pretrained:
        model.load_state_dict(model_zoo.load_url(model_urls['resnet18']), strict=False)
    return model


def resnet50(pretrained=False):
    """Constructs a ResNet-50 model.
    Args:
        pretrained (bool): If True, returns a model pre-trained on ImageNet
    """
    model = ResNet(Bottleneck, [3, 4, 6, 3])
    if pretrained:
        model.load_state_dict(model_zoo.load_url(model_urls['resnet50']), strict=False)
    return model
